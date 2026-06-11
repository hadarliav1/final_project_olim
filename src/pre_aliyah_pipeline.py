from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd


RAW_COLUMNS = {
    "aliyah_year": "שנת עליה",
    "origin_country_code_raw": "קוד ארץ מוצא",
    "origin_country": "ארץ מוצא",
    "family_cell_type_raw": "סוג משפחה",
}

EXCLUDED_ALIYAH_YEARS = {2023, 2024, 2025}


@dataclass(frozen=True)
class FeatureResult:
    feature_name: str
    output_path: Path | None
    rows: int
    status: str
    message: str


def stable_immigrant_id(raw_row_number: int, person_id: object) -> str:
    """Create a deterministic ID tied to the immutable raw extract row."""
    payload = f"{raw_row_number}|{person_id}".encode("utf-8")
    return "imm_" + hashlib.sha256(payload).hexdigest()[:16]


def read_raw_immigrants(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    missing = [v for v in RAW_COLUMNS.values() if v not in df.columns]
    if missing:
        raise ValueError(f"Missing required immigrant columns: {missing}")
    df.insert(0, "raw_row_number", np.arange(len(df), dtype=np.int64))
    df.insert(
        0,
        "immigrant_id",
        [stable_immigrant_id(r, p) for r, p in zip(df["raw_row_number"], df["person_id"])],
    )
    return df


def validate_unique_id(df: pd.DataFrame) -> None:
    duplicated = int(df["immigrant_id"].duplicated().sum())
    if duplicated:
        raise ValueError(f"immigrant_id is not unique; duplicated IDs: {duplicated}")


def normalize_raw_country_code(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    as_int = numeric.astype("Int64").astype("string")
    fallback = series.astype("string").str.strip()
    return as_int.where(numeric.notna(), fallback)


def duplicate_diagnostics(df: pd.DataFrame) -> dict[str, int]:
    exact_excluding_ids = df.drop(columns=["immigrant_id", "raw_row_number"], errors="ignore")
    return {
        "rows_total": int(len(df)),
        "immigrant_id_duplicates": int(df["immigrant_id"].duplicated().sum()),
        "person_id_duplicates": int(df["person_id"].duplicated().sum())
        if "person_id" in df.columns
        else -1,
        "exact_duplicate_records_excluding_generated_ids": int(
            exact_excluding_ids.duplicated().sum()
        ),
    }


def clean_initial_immigrants(raw_path: Path, output_path: Path, report_path: Path) -> pd.DataFrame:
    raw = read_raw_immigrants(raw_path)
    validate_unique_id(raw)

    before = len(raw)
    excluded_mask = raw[RAW_COLUMNS["aliyah_year"]].isin(EXCLUDED_ALIYAH_YEARS)
    removed = int(excluded_mask.sum())
    cleaned = raw.loc[~excluded_mask].copy()
    validate_unique_id(cleaned)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_path, index=False)

    report = {
        **duplicate_diagnostics(raw),
        "rows_before_filter": int(before),
        "rows_removed_2023_2025": removed,
        "rows_remaining": int(len(cleaned)),
        "min_aliyah_year_remaining": int(cleaned[RAW_COLUMNS["aliyah_year"]].min()),
        "max_aliyah_year_remaining": int(cleaned[RAW_COLUMNS["aliyah_year"]].max()),
    }
    pd.DataFrame([report]).to_csv(report_path, index=False)
    return cleaned


def load_country_crosswalk(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing country crosswalk {path}. Expected columns: "
            "origin_country_raw, origin_country_clean, origin_country_iso3, "
            "matching_method, match_confidence, manual_review_required, notes."
        )
    crosswalk = pd.read_csv(path)
    required = {
        "origin_country_raw",
        "origin_country_clean",
        "origin_country_iso3",
        "matching_method",
        "match_confidence",
        "manual_review_required",
        "notes",
    }
    missing = required - set(crosswalk.columns)
    if missing:
        raise ValueError(f"Country crosswalk missing columns: {sorted(missing)}")
    if crosswalk["origin_country_raw"].duplicated().any():
        raise ValueError("Country crosswalk has duplicate origin_country_raw values.")
    return crosswalk


def attach_origin_iso3(immigrants: pd.DataFrame, crosswalk: pd.DataFrame) -> pd.DataFrame:
    left = immigrants.copy()
    left["origin_country_raw"] = left[RAW_COLUMNS["origin_country"]]
    merged = left.merge(
        crosswalk,
        on="origin_country_raw",
        how="left",
        suffixes=("", "_mapped"),
        validate="many_to_one",
    )
    missing_crosswalk = int(merged["origin_country_clean"].isna().sum())
    if missing_crosswalk:
        raise ValueError(f"{missing_crosswalk} immigrant rows have no country-crosswalk row.")
    merged["country_standardization_unresolved"] = (
        merged["origin_country_iso3"].isna() | merged["manual_review_required"].astype(bool)
    )
    return merged


def write_family_feature(immigrants: pd.DataFrame, output_path: Path) -> FeatureResult:
    feature = immigrants[
        [
            "immigrant_id",
            RAW_COLUMNS["origin_country_code_raw"],
            RAW_COLUMNS["origin_country"],
            RAW_COLUMNS["aliyah_year"],
            RAW_COLUMNS["family_cell_type_raw"],
        ]
    ].rename(
        columns={
            RAW_COLUMNS["origin_country_code_raw"]: "origin_country_code_raw",
            RAW_COLUMNS["origin_country"]: "origin_country",
            RAW_COLUMNS["aliyah_year"]: "aliyah_year",
            RAW_COLUMNS["family_cell_type_raw"]: "family_cell_type",
        }
    )
    feature["family_cell_type_missing"] = feature["family_cell_type"].isna()
    feature["origin_country_code_raw"] = normalize_raw_country_code(
        feature["origin_country_code_raw"]
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    feature.to_csv(output_path, index=False)
    return FeatureResult("family_cell_type", output_path, len(feature), "built", "source column only")


def read_world_bank_wide_csv(path: Path, expected_indicator: str) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(path)
    df = pd.read_csv(path, skiprows=4)
    if "Indicator Code" not in df.columns:
        raise ValueError(f"{path} is not a standard World Bank wide CSV export.")
    indicators = set(df["Indicator Code"].dropna().unique())
    if expected_indicator not in indicators:
        raise ValueError(
            f"{path} contains {sorted(indicators)}; expected {expected_indicator}. "
            "Do not use nominal/current-dollar GDP for the PPP feature."
        )
    year_cols = [c for c in df.columns if c.isdigit()]
    long = df.melt(
        id_vars=["Country Name", "Country Code", "Indicator Name", "Indicator Code"],
        value_vars=year_cols,
        var_name="year",
        value_name="value",
    )
    long["year"] = long["year"].astype(int)
    long = long.rename(
        columns={"Country Code": "origin_country_iso3", "Country Name": "country_name"}
    )
    return long[["origin_country_iso3", "country_name", "year", "value", "Indicator Code"]]


def candidate_years(aliyah_year: int, strategy: str) -> list[int]:
    if strategy == "t_minus_1":
        return [aliyah_year - 1]
    if strategy == "rolling_3yr_pre_aliyah":
        return [aliyah_year - 3, aliyah_year - 2, aliyah_year - 1]
    if strategy == "nearest_previous_year":
        return list(range(aliyah_year - 1, 1959, -1))
    raise ValueError(f"Unknown year strategy: {strategy}")


def aggregate_external_value(
    external: pd.DataFrame,
    country_col: str,
    value_col: str,
    strategy: str,
) -> pd.DataFrame:
    rows = []
    grouped = {
        iso3: g.set_index("year").sort_index()
        for iso3, g in external.dropna(subset=[country_col]).groupby(country_col)
    }
    years = range(1990, 2023)
    for iso3, g in grouped.items():
        for aliyah_year in years:
            candidates = candidate_years(aliyah_year, strategy)
            available = g.reindex(candidates)[value_col].dropna()
            if available.empty:
                rows.append((iso3, aliyah_year, np.nan, np.nan, 0))
            elif strategy == "rolling_3yr_pre_aliyah":
                rows.append((iso3, aliyah_year, float(available.mean()), int(available.index.max()), len(available)))
            else:
                rows.append((iso3, aliyah_year, float(available.iloc[0]), int(available.index[0]), 1))
    return pd.DataFrame(
        rows,
        columns=[country_col, "aliyah_year", value_col, "source_year_used", "source_year_count"],
    )


def merge_external_feature(
    immigrants_iso3: pd.DataFrame,
    external_country_year: pd.DataFrame,
    feature_name: str,
    value_col: str,
    output_path: Path,
    year_strategy: str,
    source_cols: Iterable[str] = (),
) -> FeatureResult:
    external_agg = aggregate_external_value(
        external_country_year.rename(columns={"year": "year"}),
        "origin_country_iso3",
        value_col,
        year_strategy,
    )
    base_cols = [
        "immigrant_id",
        "origin_country_iso3",
        "country_standardization_unresolved",
        "mapping_status",
        RAW_COLUMNS["origin_country"],
        RAW_COLUMNS["aliyah_year"],
    ]
    left = immigrants_iso3[base_cols].rename(
        columns={
            RAW_COLUMNS["origin_country"]: "origin_country",
            RAW_COLUMNS["aliyah_year"]: "aliyah_year",
        }
    )
    merged = left.merge(
        external_agg,
        on=["origin_country_iso3", "aliyah_year"],
        how="left",
        validate="many_to_one",
    )
    merged[f"{feature_name}_missing"] = merged[value_col].isna()
    for col in source_cols:
        if col in external_country_year.columns and col not in merged.columns:
            merged[col] = None
    output_path.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(output_path, index=False)
    return FeatureResult(feature_name, output_path, len(merged), "built", year_strategy)


def build_gdp_features(immigrants_iso3: pd.DataFrame, gdp_path: Path, gdp_output: Path, gap_output: Path) -> list[FeatureResult]:
    gdp = read_world_bank_wide_csv(gdp_path, "NY.GDP.PCAP.PP.KD").rename(
        columns={"value": "gdp_pc_ppp_constant_intl"}
    )
    origin_result = merge_external_feature(
        immigrants_iso3,
        gdp[["origin_country_iso3", "year", "gdp_pc_ppp_constant_intl"]],
        "gdp_per_capita_ppp",
        "gdp_pc_ppp_constant_intl",
        gdp_output,
        "rolling_3yr_pre_aliyah",
    )

    agg = aggregate_external_value(
        gdp[["origin_country_iso3", "year", "gdp_pc_ppp_constant_intl"]],
        "origin_country_iso3",
        "gdp_pc_ppp_constant_intl",
        "rolling_3yr_pre_aliyah",
    )
    israel = agg.loc[agg["origin_country_iso3"].eq("ISR")].rename(
        columns={
            "gdp_pc_ppp_constant_intl": "israel_gdp_pc_ppp_constant_intl",
            "source_year_used": "israel_source_year_used",
            "source_year_count": "israel_source_year_count",
        }
    )[["aliyah_year", "israel_gdp_pc_ppp_constant_intl", "israel_source_year_used", "israel_source_year_count"]]
    origin = pd.read_csv(gdp_output)
    gap = origin.merge(israel, on="aliyah_year", how="left", validate="many_to_one")
    gap["gdp_gap_absolute_israel_minus_origin"] = (
        gap["israel_gdp_pc_ppp_constant_intl"] - gap["gdp_pc_ppp_constant_intl"]
    )
    gap["gdp_gap_ratio_origin_to_israel"] = (
        gap["gdp_pc_ppp_constant_intl"] / gap["israel_gdp_pc_ppp_constant_intl"]
    )
    gap["gdp_gap_missing"] = gap[
        ["gdp_pc_ppp_constant_intl", "israel_gdp_pc_ppp_constant_intl"]
    ].isna().any(axis=1)
    gap.to_csv(gap_output, index=False)
    return [
        origin_result,
        FeatureResult("gdp_gap_israel", gap_output, len(gap), "built", "absolute and ratio gaps"),
    ]


def build_all(config_path: Path) -> list[FeatureResult]:
    with config_path.open("r", encoding="utf-8") as f:
        try:
            import yaml
        except ImportError as exc:
            raise RuntimeError("PyYAML is required to read config/pre_aliyah_sources.yaml") from exc
        cfg = yaml.safe_load(f)

    immigrants = clean_initial_immigrants(
        Path(cfg["raw_immigrants"]),
        Path(cfg["processed_immigrants"]),
        Path(cfg["cleaning_report"]),
    )
    results = [write_family_feature(immigrants, Path(cfg["features"]["family_cell_type"]["output"]))]

    try:
        crosswalk = load_country_crosswalk(Path(cfg["mappings"]["origin_country_to_iso3"]))
        immigrants_iso3 = attach_origin_iso3(immigrants, crosswalk)
    except Exception as exc:
        results.append(
            FeatureResult(
                "external_features",
                None,
                0,
                "blocked",
                f"ISO-3 origin crosswalk unavailable or invalid: {exc}",
            )
        )
        return results

    gdp_path = Path(cfg["features"]["gdp_per_capita_ppp"]["input"])
    if gdp_path.exists():
        subprocess.run([sys.executable, "src/build_gdp_pre_aliyah_features.py"], check=True)
        gdp_output = Path(cfg["features"]["gdp_per_capita_ppp"]["output"])
        results.append(
            FeatureResult(
                "gdp_pre_aliyah_features",
                gdp_output,
                sum(1 for _ in gdp_output.open("r", encoding="utf-8")) - 1,
                "built",
                "rolling_3yr_pre_aliyah",
            )
        )
        subprocess.run([sys.executable, "src/build_historical_gdp_reconstruction.py"], check=True)
        harmonized_output = Path("data/features/gdp_pre_aliyah_features_harmonized.csv")
        results.append(
            FeatureResult(
                "gdp_pre_aliyah_features_harmonized",
                harmonized_output,
                sum(1 for _ in harmonized_output.open("r", encoding="utf-8")) - 1,
                "built",
                "world_bank_with_maddison_historical_layer",
            )
        )
    else:
        results.append(FeatureResult("gdp_pre_aliyah_features", None, 0, "pending_source", str(gdp_path)))

    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/pre_aliyah_sources.yaml")
    parser.add_argument("--report-json", default="data/processed/pipeline_results.json")
    args = parser.parse_args()

    results = build_all(Path(args.config))
    payload = [r.__dict__ | {"output_path": str(r.output_path) if r.output_path else None} for r in results]
    report_path = Path(args.report_json)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
