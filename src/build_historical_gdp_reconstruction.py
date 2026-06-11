from __future__ import annotations

import argparse
import json
import os
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


MADDISON_URL = "https://dataverse.nl/api/access/datafile/421302"
MADDISON_VERSION = "MPD 2023"
MADDISON_CITATION = (
    "Bolt, Jutta and Jan Luiten van Zanden (2024), Maddison style estimates of "
    "the evolution of the world economy: A new 2023 update, Journal of Economic "
    "Surveys. DOI: 10.1111/joes.12618"
)

APPROVED_HISTORICAL_ENTITIES = {
    'בריה"מ': {
        "maddison_code": "SUN",
        "maddison_country": "Former USSR",
        "display_name": "USSR",
    },
    "יוגוסלביה": {
        "maddison_code": "YUG",
        "maddison_country": "Former Yugoslavia",
        "display_name": "Yugoslavia",
    },
    "צ'כוסלובקיה": {
        "maddison_code": "CSK",
        "maddison_country": "Czechoslovakia",
        "display_name": "Czechoslovakia",
    },
}


def ensure_maddison_raw(raw_dir: Path, raw_file: Path, manifest_path: Path) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    if not raw_file.exists():
        urllib.request.urlretrieve(MADDISON_URL, raw_file)

    manifest = pd.DataFrame(
        [
            {
                "download_date_utc": datetime.now(UTC).date().isoformat(),
                "provider": "Maddison Project Database / DataverseNL",
                "dataset_version": MADDISON_VERSION,
                "download_url": MADDISON_URL,
                "raw_file": str(raw_file),
                "citation": MADDISON_CITATION,
                "notes": (
                    "Approved historical GDP source for USSR, Yugoslavia, and "
                    "Czechoslovakia. Raw Excel file saved unchanged."
                ),
            }
        ]
    )
    manifest.to_csv(manifest_path, index=False)


def source_years(aliyah_year: int) -> list[int]:
    return [aliyah_year - 3, aliyah_year - 2, aliyah_year - 1]


def load_maddison_historical(raw_file: Path) -> pd.DataFrame:
    full = pd.read_excel(raw_file, sheet_name="Full data")
    required = {"countrycode", "country", "year", "gdppc"}
    missing = required - set(full.columns)
    if missing:
        raise ValueError(f"Maddison Full data sheet missing columns: {sorted(missing)}")

    keep_codes = {meta["maddison_code"] for meta in APPROVED_HISTORICAL_ENTITIES.values()}
    historical = full.loc[full["countrycode"].isin(keep_codes)].copy()
    historical["year"] = historical["year"].astype(int)
    historical["gdppc"] = pd.to_numeric(historical["gdppc"], errors="coerce")
    return historical[["countrycode", "country", "year", "gdppc"]]


def aggregate_historical_gdp(maddison: pd.DataFrame) -> pd.DataFrame:
    rows = []
    by_code = {
        code: group.set_index("year")["gdppc"].sort_index()
        for code, group in maddison.groupby("countrycode")
    }
    for origin_country, meta in APPROVED_HISTORICAL_ENTITIES.items():
        series = by_code.get(meta["maddison_code"], pd.Series(dtype=float))
        for aliyah_year in range(1990, 2023):
            values = series.reindex(source_years(aliyah_year)).dropna()
            rows.append(
                {
                    "origin_country": origin_country,
                    "aliyah_year": aliyah_year,
                    "historical_origin_gdp_per_capita_ppp": (
                        float(values.mean()) if not values.empty else pd.NA
                    ),
                }
            )
    return pd.DataFrame(rows)


def build_historical_features(base: pd.DataFrame, historical_years: pd.DataFrame) -> pd.DataFrame:
    feature = base[["immigrant_id", "origin_country", "aliyah_year"]].merge(
        historical_years,
        on=["origin_country", "aliyah_year"],
        how="left",
        validate="many_to_one",
    )
    feature["gdp_source"] = "unresolved"
    feature.loc[
        feature["historical_origin_gdp_per_capita_ppp"].notna(), "gdp_source"
    ] = "maddison_historical"
    return feature[
        [
            "immigrant_id",
            "origin_country",
            "aliyah_year",
            "historical_origin_gdp_per_capita_ppp",
            "gdp_source",
        ]
    ]


def build_harmonized_features(base: pd.DataFrame, historical: pd.DataFrame) -> pd.DataFrame:
    merged = base.merge(
        historical[["immigrant_id", "historical_origin_gdp_per_capita_ppp", "gdp_source"]],
        on="immigrant_id",
        how="left",
        validate="one_to_one",
        suffixes=("", "_historical"),
    )

    merged["final_origin_gdp_per_capita_ppp"] = merged["origin_gdp_per_capita_ppp"]
    use_historical = (
        merged["final_origin_gdp_per_capita_ppp"].isna()
        & merged["historical_origin_gdp_per_capita_ppp"].notna()
    )
    merged.loc[use_historical, "final_origin_gdp_per_capita_ppp"] = merged.loc[
        use_historical, "historical_origin_gdp_per_capita_ppp"
    ]
    merged["final_israel_gdp_per_capita_ppp"] = merged["israel_gdp_per_capita_ppp"]
    merged["final_gdp_gap_absolute"] = (
        merged["final_israel_gdp_per_capita_ppp"]
        - merged["final_origin_gdp_per_capita_ppp"]
    )
    merged["final_gdp_gap_ratio"] = (
        merged["final_origin_gdp_per_capita_ppp"]
        / merged["final_israel_gdp_per_capita_ppp"]
    )

    merged["gdp_source"] = "missing"
    merged.loc[merged["origin_gdp_per_capita_ppp"].notna(), "gdp_source"] = "world_bank"
    merged.loc[use_historical, "gdp_source"] = "maddison_historical"
    return merged[
        [
            "immigrant_id",
            "final_origin_gdp_per_capita_ppp",
            "final_israel_gdp_per_capita_ppp",
            "final_gdp_gap_absolute",
            "final_gdp_gap_ratio",
            "gdp_source",
        ]
    ]


def validation_report(base: pd.DataFrame, harmonized: pd.DataFrame) -> pd.DataFrame:
    total = len(harmonized)
    before_missing = int(base["origin_gdp_per_capita_ppp"].isna().sum())
    source_counts = harmonized["gdp_source"].value_counts().to_dict()
    wb_rows = int(source_counts.get("world_bank", 0))
    maddison_rows = int(source_counts.get("maddison_historical", 0))
    missing_rows = int(source_counts.get("missing", 0))

    rows = [
        {
            "metric": "rows_covered_by_world_bank_gdp",
            "origin_country": "__ALL__",
            "rows": wb_rows,
            "pct_of_total": wb_rows / total * 100,
        },
        {
            "metric": "rows_covered_by_maddison_gdp",
            "origin_country": "__ALL__",
            "rows": maddison_rows,
            "pct_of_total": maddison_rows / total * 100,
        },
        {
            "metric": "remaining_missing_rows",
            "origin_country": "__ALL__",
            "rows": missing_rows,
            "pct_of_total": missing_rows / total * 100,
        },
        {
            "metric": "total_missingness_reduction",
            "origin_country": "__ALL__",
            "rows": before_missing - missing_rows,
            "pct_of_total": (before_missing - missing_rows) / total * 100,
        },
        {
            "metric": "unresolved_historical_rows_remaining",
            "origin_country": "__ALL__",
            "rows": int(
                base.loc[
                    base["origin_country"].isin(APPROVED_HISTORICAL_ENTITIES)
                    & harmonized["gdp_source"].eq("missing")
                ].shape[0]
            ),
            "pct_of_total": (
                base.loc[
                    base["origin_country"].isin(APPROVED_HISTORICAL_ENTITIES)
                    & harmonized["gdp_source"].eq("missing")
                ].shape[0]
                / total
                * 100
            ),
        },
    ]

    joined = base[["immigrant_id", "origin_country"]].merge(
        harmonized[["immigrant_id", "gdp_source"]],
        on="immigrant_id",
        how="left",
        validate="one_to_one",
    )
    for origin_country, meta in APPROVED_HISTORICAL_ENTITIES.items():
        entity = joined.loc[joined["origin_country"].eq(origin_country)]
        covered = int(entity["gdp_source"].eq("maddison_historical").sum())
        rows.append(
            {
                "metric": "coverage_by_historical_entity",
                "origin_country": meta["display_name"],
                "rows": covered,
                "pct_of_total": covered / total * 100,
            }
        )
    return pd.DataFrame(rows)


def annotate_bar(ax: plt.Axes, bars, total: int) -> None:
    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{int(height):,}\n{height / total * 100:.1f}%",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
        )


def save_visuals(base: pd.DataFrame, harmonized: pd.DataFrame, output_dir: Path) -> None:
    from build_gdp_interpretation_visuals import (
        save_gdp_by_period_outcome,
        save_gdp_level_leave_rate,
        save_top_origin_leavers,
        setup_style,
        write_index,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    for old_png in output_dir.glob("*.png"):
        old_png.unlink()

    df = base[
        ["immigrant_id", "origin_country", "origin_country_iso3", "aliyah_year"]
    ].merge(harmonized, on="immigrant_id", how="inner", validate="one_to_one")

    immigrants = pd.read_csv(
        "data/processed/immigrants_clean_pre_2023.csv",
        usecols=["immigrant_id", "האם עזב?"],
        low_memory=False,
    )
    df = immigrants.merge(df, on="immigrant_id", how="inner", validate="one_to_one")
    df["left_israel"] = pd.to_numeric(df["האם עזב?"], errors="coerce").eq(1)
    df["outcome_label"] = df["left_israel"].map(
        {False: "Stayed in Israel", True: "Left Israel"}
    )
    setup_style()
    save_gdp_by_period_outcome(df, output_dir)
    save_top_origin_leavers(df, output_dir)
    save_gdp_level_leave_rate(df, output_dir)
    write_index(df, output_dir)


def write_presentation_note(path: Path) -> None:
    path.write_text(
        """# Historical GDP Reconstruction Explanation

Historical GDP reconstruction was needed because many origin-country labels refer to dissolved states, especially the USSR. Leaving those rows missing would remove a large, historically meaningful Aliyah cohort from GDP-based analysis.

The USSR was not mapped to Russia because that would impose a modern successor-state assumption that is not present in the immigrant records. The same principle applies to Yugoslavia and Czechoslovakia: the historical entity is kept explicit.

Maddison Project Database 2023 was selected because it provides long-run GDP per capita series for approved historical entities, including Former USSR, Former Yugoslavia, and Czechoslovakia. World Bank GDP remains the source for modern ISO3 countries.

Limitations remain. Maddison and World Bank series are not identical measurement systems, and unresolved historical labels outside the approved list remain missing. The harmonized table therefore records the GDP source for every row instead of silently mixing sources.

Source transparency matters because the feature is used as historical context, not individual income. Clear source labels make the reconstruction reproducible, auditable, and easier to explain in presentation settings.
""",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-gdp", default="data/features/gdp_pre_aliyah_features.csv")
    parser.add_argument("--raw-dir", default="data/raw/maddison")
    parser.add_argument("--raw-file", default="data/raw/maddison/mpd2023_web.xlsx")
    parser.add_argument("--historical-features", default="data/features/historical_gdp_features.csv")
    parser.add_argument(
        "--harmonized-features",
        default="data/features/gdp_pre_aliyah_features_harmonized.csv",
    )
    parser.add_argument(
        "--validation-report",
        default="data/processed/historical_gdp_validation_report.csv",
    )
    parser.add_argument("--figures", default="outputs/figures/pre_aliyah_gdp")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    raw_file = Path(args.raw_file)
    ensure_maddison_raw(raw_dir, raw_file, raw_dir / "download_manifest.csv")

    base = pd.read_csv(args.base_gdp, low_memory=False)
    maddison = load_maddison_historical(raw_file)
    historical_years = aggregate_historical_gdp(maddison)
    historical = build_historical_features(base, historical_years)
    harmonized = build_harmonized_features(base, historical)
    report = validation_report(base, harmonized)

    Path(args.historical_features).parent.mkdir(parents=True, exist_ok=True)
    historical.to_csv(args.historical_features, index=False)
    Path(args.harmonized_features).parent.mkdir(parents=True, exist_ok=True)
    harmonized.to_csv(args.harmonized_features, index=False)
    Path(args.validation_report).parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(args.validation_report, index=False)

    figure_dir = Path(args.figures)
    save_visuals(base, harmonized, figure_dir)
    write_presentation_note(figure_dir / "gdp_presentation_explanation.md")

    summary = {
        "historical_feature_rows": len(historical),
        "harmonized_feature_rows": len(harmonized),
        "world_bank_rows": int(harmonized["gdp_source"].eq("world_bank").sum()),
        "maddison_historical_rows": int(
            harmonized["gdp_source"].eq("maddison_historical").sum()
        ),
        "missing_rows": int(harmonized["gdp_source"].eq("missing").sum()),
        "completed_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat(),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
