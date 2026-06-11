from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


RAW_COUNTRY_COL = "ארץ מוצא"
RAW_ALIYAH_YEAR_COL = "שנת עליה"
EXPECTED_INDICATOR = "NY.GDP.PCAP.PP.KD"


def read_world_bank_ppp_gdp(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing required World Bank PPP GDP file: {path}. "
            f"Expected indicator {EXPECTED_INDICATOR} in standard bulk CSV format."
        )
    df = pd.read_csv(path, skiprows=4)
    required = {"Country Name", "Country Code", "Indicator Name", "Indicator Code"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"World Bank GDP file missing required columns: {sorted(missing)}")
    indicators = set(df["Indicator Code"].dropna().unique())
    if indicators != {EXPECTED_INDICATOR}:
        raise ValueError(
            f"Wrong GDP indicator. Found {sorted(indicators)}; expected only {EXPECTED_INDICATOR}."
        )
    year_cols = [c for c in df.columns if c.isdigit()]
    if not year_cols:
        raise ValueError("World Bank GDP file has no annual year columns.")
    long = df.melt(
        id_vars=["Country Name", "Country Code", "Indicator Name", "Indicator Code"],
        value_vars=year_cols,
        var_name="year",
        value_name="gdp_per_capita_ppp",
    )
    long["year"] = long["year"].astype(int)
    long["gdp_per_capita_ppp"] = pd.to_numeric(long["gdp_per_capita_ppp"], errors="coerce")
    return long.rename(
        columns={"Country Name": "country_name", "Country Code": "origin_country_iso3"}
    )[["origin_country_iso3", "country_name", "year", "gdp_per_capita_ppp"]]


def attach_country_standardization(immigrants: pd.DataFrame, crosswalk: pd.DataFrame) -> pd.DataFrame:
    needed = [
        "origin_country_raw",
        "origin_country_iso3",
        "manual_review_required",
        "mapping_status",
    ]
    missing = set(needed) - set(crosswalk.columns)
    if missing:
        raise ValueError(f"Country crosswalk missing columns: {sorted(missing)}")
    base = immigrants.rename(
        columns={RAW_COUNTRY_COL: "origin_country", RAW_ALIYAH_YEAR_COL: "aliyah_year"}
    ).copy()
    base["origin_country_raw"] = base["origin_country"]
    merged = base.merge(crosswalk[needed], on="origin_country_raw", how="left", validate="many_to_one")
    if merged["mapping_status"].isna().any():
        raise ValueError("Some immigrant rows have no country-crosswalk entry.")
    merged["country_standardization_unresolved"] = (
        merged["origin_country_iso3"].isna() | merged["manual_review_required"].astype(bool)
    )
    return merged


def source_years(aliyah_year: int, strategy: str) -> list[int]:
    if strategy == "aliyah_year":
        return [aliyah_year]
    if strategy == "t_minus_1":
        return [aliyah_year - 1]
    if strategy == "rolling_3yr_pre_aliyah":
        return [aliyah_year - 3, aliyah_year - 2, aliyah_year - 1]
    raise ValueError(f"Unknown GDP year strategy: {strategy}")


def build_country_year_strategy(gdp_long: pd.DataFrame, strategy: str) -> pd.DataFrame:
    rows = []
    gdp_map = {
        iso3: group.set_index("year")["gdp_per_capita_ppp"].sort_index()
        for iso3, group in gdp_long.groupby("origin_country_iso3")
    }
    for iso3, series in gdp_map.items():
        for aliyah_year in range(1990, 2023):
            years = source_years(aliyah_year, strategy)
            values = series.reindex(years).dropna()
            if values.empty:
                rows.append(
                    {
                        "origin_country_iso3": iso3,
                        "aliyah_year": aliyah_year,
                        "gdp_value": math.nan,
                        "gdp_source_year_used": "",
                        "gdp_source_year_count": 0,
                        "partial_window_flag": strategy == "rolling_3yr_pre_aliyah",
                    }
                )
            else:
                rows.append(
                    {
                        "origin_country_iso3": iso3,
                        "aliyah_year": aliyah_year,
                        "gdp_value": float(values.mean()),
                        "gdp_source_year_used": ",".join(str(int(y)) for y in values.index),
                        "gdp_source_year_count": int(len(values)),
                        "partial_window_flag": strategy == "rolling_3yr_pre_aliyah"
                        and len(values) < len(years),
                    }
                )
    return pd.DataFrame(rows)


def strategy_comparison(base: pd.DataFrame, gdp_long: pd.DataFrame) -> pd.DataFrame:
    rows = []
    resolved = base.loc[~base["country_standardization_unresolved"]].copy()
    for strategy in ["aliyah_year", "t_minus_1", "rolling_3yr_pre_aliyah"]:
        country_year = build_country_year_strategy(gdp_long, strategy)
        merged = resolved[["immigrant_id", "origin_country_iso3", "aliyah_year"]].merge(
            country_year,
            on=["origin_country_iso3", "aliyah_year"],
            how="left",
            validate="many_to_one",
        )
        rows.append(
            {
                "strategy": strategy,
                "resolved_iso3_rows": len(resolved),
                "gdp_matched_rows": int(merged["gdp_value"].notna().sum()),
                "gdp_missing_rows": int(merged["gdp_value"].isna().sum()),
                "gdp_missing_pct_among_resolved": merged["gdp_value"].isna().mean() * 100,
                "recommendation": "preferred"
                if strategy == "rolling_3yr_pre_aliyah"
                else "comparison_only",
                "academic_rationale": (
                    "Uses only pre-Aliyah years and smooths short-run macro volatility."
                    if strategy == "rolling_3yr_pre_aliyah"
                    else "Evaluated for sensitivity; not selected as primary alignment."
                ),
            }
        )
    return pd.DataFrame(rows)


def build_features(base: pd.DataFrame, gdp_long: pd.DataFrame) -> pd.DataFrame:
    strategy = "rolling_3yr_pre_aliyah"
    country_year = build_country_year_strategy(gdp_long, strategy)
    origin = country_year.rename(
        columns={
            "gdp_value": "origin_gdp_per_capita_ppp",
            "gdp_source_year_count": "origin_gdp_source_year_count",
            "partial_window_flag": "origin_gdp_partial_window_flag",
        }
    )
    israel = country_year.loc[country_year["origin_country_iso3"].eq("ISR")].rename(
        columns={
            "gdp_value": "israel_gdp_per_capita_ppp",
            "gdp_source_year_used": "israel_gdp_source_year_used",
            "gdp_source_year_count": "israel_gdp_source_year_count",
            "partial_window_flag": "israel_gdp_partial_window_flag",
        }
    )[
        [
            "aliyah_year",
            "israel_gdp_per_capita_ppp",
            "israel_gdp_source_year_used",
            "israel_gdp_source_year_count",
            "israel_gdp_partial_window_flag",
        ]
    ]

    feature = base[
        [
            "immigrant_id",
            "origin_country",
            "origin_country_iso3",
            "aliyah_year",
            "country_standardization_unresolved",
        ]
    ].merge(
        origin[
            [
                "origin_country_iso3",
                "aliyah_year",
                "gdp_source_year_used",
                "origin_gdp_per_capita_ppp",
                "origin_gdp_source_year_count",
                "origin_gdp_partial_window_flag",
            ]
        ],
        on=["origin_country_iso3", "aliyah_year"],
        how="left",
        validate="many_to_one",
    )
    feature = feature.merge(israel, on="aliyah_year", how="left", validate="many_to_one")
    feature["gdp_gap_absolute"] = (
        feature["israel_gdp_per_capita_ppp"] - feature["origin_gdp_per_capita_ppp"]
    )
    feature["gdp_gap_ratio"] = (
        feature["origin_gdp_per_capita_ppp"] / feature["israel_gdp_per_capita_ppp"]
    )
    feature["gdp_missing_flag"] = feature[
        ["origin_gdp_per_capita_ppp", "israel_gdp_per_capita_ppp"]
    ].isna().any(axis=1)
    feature["gdp_imputation_flag"] = False
    feature["quality_flag"] = "ok"
    feature.loc[feature["country_standardization_unresolved"], "quality_flag"] = (
        "missing_origin_gdp_unresolved_country"
    )
    feature.loc[
        ~feature["country_standardization_unresolved"]
        & feature["origin_gdp_per_capita_ppp"].isna(),
        "quality_flag",
    ] = "missing_origin_gdp_world_bank_coverage"
    partial_window = feature["origin_gdp_partial_window_flag"].map(
        lambda value: bool(value) if pd.notna(value) else False
    )
    feature.loc[partial_window & feature["quality_flag"].eq("ok"), "quality_flag"] = (
        "partial_rolling_window"
    )
    return feature[
        [
            "immigrant_id",
            "origin_country",
            "origin_country_iso3",
            "aliyah_year",
            "gdp_source_year_used",
            "origin_gdp_per_capita_ppp",
            "israel_gdp_per_capita_ppp",
            "gdp_gap_absolute",
            "gdp_gap_ratio",
            "gdp_missing_flag",
            "gdp_imputation_flag",
            "country_standardization_unresolved",
            "quality_flag",
        ]
    ]


def validation_report(feature: pd.DataFrame, comparison: pd.DataFrame, gdp_long: pd.DataFrame) -> pd.DataFrame:
    total = len(feature)
    unresolved = int(feature["country_standardization_unresolved"].sum())
    gdp_missing = int(feature["gdp_missing_flag"].sum())
    missing_by_country = (
        feature.loc[feature["gdp_missing_flag"]]
        .groupby(["origin_country", "origin_country_iso3", "quality_flag"], dropna=False)
        .size()
        .sort_values(ascending=False)
        .head(20)
        .reset_index(name="rows")
        .to_dict("records")
    )
    by_country = (
        feature.loc[~feature["gdp_missing_flag"]]
        .groupby(["origin_country", "origin_country_iso3"], dropna=False)[
            "origin_gdp_per_capita_ppp"
        ]
        .median()
        .reset_index()
    )
    top = by_country.sort_values("origin_gdp_per_capita_ppp", ascending=False).head(10)
    bottom = by_country.sort_values("origin_gdp_per_capita_ppp", ascending=True).head(10)
    israel_missing_years = (
        feature.loc[feature["israel_gdp_per_capita_ppp"].isna(), "aliyah_year"]
        .drop_duplicates()
        .sort_values()
        .tolist()
    )
    report = {
        "total_rows": total,
        "rows_with_resolved_iso3": int((~feature["country_standardization_unresolved"]).sum()),
        "rows_with_unresolved_country": unresolved,
        "gdp_matched_rows": int((~feature["gdp_missing_flag"]).sum()),
        "gdp_missing_rows": gdp_missing,
        "gdp_missing_percentage": gdp_missing / total * 100,
        "top_missing_countries_by_row_count_json": json.dumps(missing_by_country, ensure_ascii=False),
        "feature_aliyah_year_min": int(feature["aliyah_year"].min()),
        "feature_aliyah_year_max": int(feature["aliyah_year"].max()),
        "world_bank_year_min": int(gdp_long["year"].min()),
        "world_bank_year_max": int(gdp_long["year"].max()),
        "origin_gdp_min": float(feature["origin_gdp_per_capita_ppp"].min()),
        "origin_gdp_p1": float(feature["origin_gdp_per_capita_ppp"].quantile(0.01)),
        "origin_gdp_median": float(feature["origin_gdp_per_capita_ppp"].median()),
        "origin_gdp_p99": float(feature["origin_gdp_per_capita_ppp"].quantile(0.99)),
        "origin_gdp_max": float(feature["origin_gdp_per_capita_ppp"].max()),
        "top_10_median_gdp_countries_json": top.to_json(orient="records", force_ascii=False),
        "bottom_10_median_gdp_countries_json": bottom.to_json(orient="records", force_ascii=False),
        "israel_gdp_available_all_needed_years": len(israel_missing_years) == 0,
        "israel_gdp_missing_aliyah_years_json": json.dumps(israel_missing_years),
        "year_alignment_comparison_json": comparison.to_json(orient="records", force_ascii=False),
        "recommended_year_alignment": "rolling_3yr_pre_aliyah",
        "recommended_year_alignment_rationale": (
            "Uses only information from before Aliyah and reduces sensitivity to one-year macro volatility."
        ),
    }
    return pd.DataFrame([report])


def save_visuals(feature: pd.DataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    plotted = feature.loc[~feature["gdp_missing_flag"]].copy()

    plt.figure(figsize=(8, 5))
    plotted["origin_gdp_per_capita_ppp"].plot(kind="hist", bins=60)
    plt.xlabel("Origin GDP per capita, PPP (constant 2021 international $)")
    plt.ylabel("Immigrant rows")
    plt.title("Distribution of origin GDP per capita PPP")
    plt.tight_layout()
    plt.savefig(output_dir / "origin_gdp_distribution.png", dpi=200)
    plt.close()

    med = (
        plotted.groupby(["origin_country", "origin_country_iso3"])["origin_gdp_per_capita_ppp"]
        .median()
        .reset_index()
    )
    top_bottom = pd.concat(
        [
            med.sort_values("origin_gdp_per_capita_ppp", ascending=True).head(10),
            med.sort_values("origin_gdp_per_capita_ppp", ascending=False).head(10),
        ]
    )
    plt.figure(figsize=(9, 7))
    labels = top_bottom["origin_country_iso3"]
    plt.barh(labels, top_bottom["origin_gdp_per_capita_ppp"])
    plt.xlabel("Median origin GDP per capita PPP")
    plt.title("Bottom and top origin countries by median GDP")
    plt.tight_layout()
    plt.savefig(output_dir / "top_bottom_10_median_origin_gdp.png", dpi=200)
    plt.close()

    major = (
        plotted.groupby("origin_country_iso3").size().sort_values(ascending=False).head(8).index.tolist()
    )
    trend = (
        plotted.loc[plotted["origin_country_iso3"].isin(major)]
        .groupby(["aliyah_year", "origin_country_iso3"])["gdp_gap_absolute"]
        .median()
        .reset_index()
    )
    plt.figure(figsize=(10, 6))
    for country, group in trend.groupby("origin_country_iso3"):
        plt.plot(group["aliyah_year"], group["gdp_gap_absolute"], label=country)
    plt.xlabel("Aliyah year")
    plt.ylabel("Median GDP gap: Israel minus origin")
    plt.title("GDP gap over Aliyah years for major resolved origin groups")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(output_dir / "gdp_gap_major_origin_groups.png", dpi=200)
    plt.close()


def write_presentation_note(path: Path) -> None:
    path.write_text(
        """# GDP Pre-Aliyah Feature Explanation

GDP per capita PPP measures average economic output per person adjusted for differences in purchasing power across countries. Constant international dollars are used because they improve cross-country comparability and reduce distortions from inflation and exchange-rate movements.

The feature uses World Bank indicator NY.GDP.PCAP.PP.KD. For each immigrant, origin-country GDP and Israel GDP are aligned to the three years before Aliyah and averaged. The absolute GDP gap is Israel GDP minus origin GDP. The ratio gap is origin GDP divided by Israel GDP.

Historical or unresolved origin-country labels, especially USSR, remain missing rather than being forced into modern successor countries. This avoids false precision and protects measurement validity.

Interpretation caveat: GDP is a country-level contextual measure, not an individual income measure. Missingness for historical countries is substantively meaningful and must be included in later sensitivity analysis.
""",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--immigrants", default="data/processed/immigrants_clean_pre_2023.csv")
    parser.add_argument("--crosswalk", default="data/mappings/origin_country_to_iso3.csv")
    parser.add_argument("--gdp", default="data/gdp/API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1700.csv")
    parser.add_argument("--features", default="data/features/gdp_pre_aliyah_features.csv")
    parser.add_argument("--report", default="data/processed/gdp_feature_validation_report.csv")
    parser.add_argument("--figures", default="outputs/figures/pre_aliyah_gdp")
    args = parser.parse_args()

    immigrants = pd.read_csv(
        args.immigrants,
        usecols=["immigrant_id", RAW_COUNTRY_COL, RAW_ALIYAH_YEAR_COL],
        low_memory=False,
    )
    crosswalk = pd.read_csv(args.crosswalk, keep_default_na=False)
    gdp_long = read_world_bank_ppp_gdp(Path(args.gdp))
    base = attach_country_standardization(immigrants, crosswalk)
    comparison = strategy_comparison(base, gdp_long)
    feature = build_features(base, gdp_long)

    Path(args.features).parent.mkdir(parents=True, exist_ok=True)
    feature.to_csv(args.features, index=False)
    report = validation_report(feature, comparison, gdp_long)
    report.to_csv(args.report, index=False)
    figure_dir = Path(args.figures)
    save_visuals(feature, figure_dir)
    write_presentation_note(figure_dir / "gdp_presentation_explanation.md")

    print(
        json.dumps(
            {
                "feature_rows": len(feature),
                "gdp_matched_rows": int((~feature["gdp_missing_flag"]).sum()),
                "gdp_missing_rows": int(feature["gdp_missing_flag"].sum()),
                "recommended_year_alignment": "rolling_3yr_pre_aliyah",
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
