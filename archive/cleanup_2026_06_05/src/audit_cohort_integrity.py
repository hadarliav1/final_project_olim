from __future__ import annotations

import zipfile
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "master_analysis_dataset.csv"
ALL_FEATURES_ZIP = ROOT / "all_features_by_id.csv.zip"
ALL_FEATURES_MEMBER = "all_features_by_id.csv"
PRE_2023 = ROOT / "data" / "processed" / "immigrants_clean_pre_2023.csv"
OUT_CSV = ROOT / "cohort_integrity_audit.csv"
OUT_MD = ROOT / "cohort_integrity_report.md"

APPROVED_START = 1990
APPROVED_END = 2022
EXCLUDED_YEARS = [2023, 2024, 2025]


def read_zip_features() -> pd.DataFrame:
    with zipfile.ZipFile(ALL_FEATURES_ZIP) as zf:
        with zf.open(ALL_FEATURES_MEMBER) as fh:
            return pd.read_csv(fh)


def cohort_label(year: int) -> str:
    if APPROVED_START <= year <= APPROVED_END:
        return "approved_1990_2022"
    if year in EXCLUDED_YEARS:
        return f"excluded_{year}"
    return "outside_expected_range"


def main() -> None:
    master_years = pd.read_csv(MASTER, usecols=["immigrant_id", "שנת עליה", "aliyah_year"])
    master_years = master_years.rename(columns={"שנת עליה": "original_aliyah_year"})
    master_years["year_columns_match"] = master_years["original_aliyah_year"].eq(master_years["aliyah_year"])

    zip_features = read_zip_features()
    post_feature_cols = [c for c in zip_features.columns if c not in {"id", "aliyah_year"}]

    pre_2023_years = pd.read_csv(PRE_2023, usecols=["person_id", "שנת עליה"]).rename(
        columns={"person_id": "id", "שנת עליה": "aliyah_year"}
    )

    rows: list[dict] = []

    by_year = (
        master_years["original_aliyah_year"]
        .value_counts()
        .sort_index()
        .rename_axis("aliyah_year")
        .reset_index(name="row_count")
    )
    for _, row in by_year.iterrows():
        year = int(row["aliyah_year"])
        rows.append(
            {
                "audit_section": "row_count_by_aliyah_year",
                "item": "master_analysis_dataset",
                "feature": "",
                "aliyah_year": year,
                "cohort": cohort_label(year),
                "row_count": int(row["row_count"]),
                "covered_rows": "",
                "missing_rows": "",
                "coverage_pct": "",
                "aliyah_year_min": "",
                "aliyah_year_max": "",
                "excluded_years_appear": year in EXCLUDED_YEARS,
                "excluded_rows_2023": int(row["row_count"]) if year == 2023 else 0,
                "excluded_rows_2024": int(row["row_count"]) if year == 2024 else 0,
                "excluded_rows_2025": int(row["row_count"]) if year == 2025 else 0,
                "note": "Total master row count by original Aliyah year.",
            }
        )

    approved_mask = master_years["original_aliyah_year"].between(APPROVED_START, APPROVED_END)
    summary_counts = {
        "1990-2022": int(approved_mask.sum()),
        "2023": int(master_years["original_aliyah_year"].eq(2023).sum()),
        "2024": int(master_years["original_aliyah_year"].eq(2024).sum()),
        "2025": int(master_years["original_aliyah_year"].eq(2025).sum()),
    }
    for label, count in summary_counts.items():
        rows.append(
            {
                "audit_section": "cohort_summary",
                "item": label,
                "feature": "",
                "aliyah_year": "",
                "cohort": "approved_1990_2022" if label == "1990-2022" else f"excluded_{label}",
                "row_count": count,
                "covered_rows": "",
                "missing_rows": "",
                "coverage_pct": "",
                "aliyah_year_min": "",
                "aliyah_year_max": "",
                "excluded_years_appear": label != "1990-2022",
                "excluded_rows_2023": summary_counts["2023"] if label == "2023" else "",
                "excluded_rows_2024": summary_counts["2024"] if label == "2024" else "",
                "excluded_rows_2025": summary_counts["2025"] if label == "2025" else "",
                "note": "Requested cohort row-count summary.",
            }
        )

    zip_excluded_counts = {
        year: int(zip_features["aliyah_year"].eq(year).sum()) for year in EXCLUDED_YEARS
    }
    rows.append(
        {
            "audit_section": "post_aliyah_table_build_scope",
            "item": "all_features_by_id.csv.zip",
            "feature": "",
            "aliyah_year": "",
            "cohort": "full_1990_2025",
            "row_count": len(zip_features),
            "covered_rows": "",
            "missing_rows": "",
            "coverage_pct": "",
            "aliyah_year_min": int(zip_features["aliyah_year"].min()),
            "aliyah_year_max": int(zip_features["aliyah_year"].max()),
            "excluded_years_appear": any(v > 0 for v in zip_excluded_counts.values()),
            "excluded_rows_2023": zip_excluded_counts[2023],
            "excluded_rows_2024": zip_excluded_counts[2024],
            "excluded_rows_2025": zip_excluded_counts[2025],
            "note": "Post-Aliyah all-features ZIP includes excluded years; it was not built only on 1990-2022.",
        }
    )

    pre_excluded_counts = {year: int(pre_2023_years["aliyah_year"].eq(year).sum()) for year in EXCLUDED_YEARS}
    rows.append(
        {
            "audit_section": "approved_pre_2023_reference_scope",
            "item": "data/processed/immigrants_clean_pre_2023.csv",
            "feature": "",
            "aliyah_year": "",
            "cohort": "approved_1990_2022",
            "row_count": len(pre_2023_years),
            "covered_rows": "",
            "missing_rows": "",
            "coverage_pct": "",
            "aliyah_year_min": int(pre_2023_years["aliyah_year"].min()),
            "aliyah_year_max": int(pre_2023_years["aliyah_year"].max()),
            "excluded_years_appear": any(v > 0 for v in pre_excluded_counts.values()),
            "excluded_rows_2023": pre_excluded_counts[2023],
            "excluded_rows_2024": pre_excluded_counts[2024],
            "excluded_rows_2025": pre_excluded_counts[2025],
            "note": "This is the previously approved analytical cohort reference.",
        }
    )

    for feature in post_feature_cols:
        covered_mask = zip_features[feature].notna()
        covered = int(covered_mask.sum())
        missing = int(len(zip_features) - covered)
        covered_years = zip_features.loc[covered_mask, "aliyah_year"]
        excluded_by_feature = {
            year: int((covered_mask & zip_features["aliyah_year"].eq(year)).sum()) for year in EXCLUDED_YEARS
        }
        rows.append(
            {
                "audit_section": "post_aliyah_feature_coverage",
                "item": "all_features_by_id.csv.zip",
                "feature": feature,
                "aliyah_year": "",
                "cohort": "full_1990_2025",
                "row_count": len(zip_features),
                "covered_rows": covered,
                "missing_rows": missing,
                "coverage_pct": covered / len(zip_features) * 100,
                "aliyah_year_min": int(covered_years.min()) if covered else "",
                "aliyah_year_max": int(covered_years.max()) if covered else "",
                "excluded_years_appear": any(v > 0 for v in excluded_by_feature.values()),
                "excluded_rows_2023": excluded_by_feature[2023],
                "excluded_rows_2024": excluded_by_feature[2024],
                "excluded_rows_2025": excluded_by_feature[2025],
                "note": "Feature coverage is measured as non-missing rows in the ZIP feature table.",
            }
        )

    recommendations = [
        ("correlation_analysis", "Use master_analysis_dataset.csv filtered to Aliyah years 1990-2022."),
        ("propensity_score_modeling", "Use master_analysis_dataset.csv filtered to Aliyah years 1990-2022."),
        ("hazard_modeling", "Use master_analysis_dataset.csv filtered to Aliyah years 1990-2022."),
    ]
    for item, note in recommendations:
        rows.append(
            {
                "audit_section": "modeling_dataset_recommendation",
                "item": item,
                "feature": "",
                "aliyah_year": "",
                "cohort": "approved_1990_2022",
                "row_count": summary_counts["1990-2022"],
                "covered_rows": "",
                "missing_rows": "",
                "coverage_pct": "",
                "aliyah_year_min": APPROVED_START,
                "aliyah_year_max": APPROVED_END,
                "excluded_years_appear": False,
                "excluded_rows_2023": 0,
                "excluded_rows_2024": 0,
                "excluded_rows_2025": 0,
                "note": note,
            }
        )

    audit = pd.DataFrame(rows)
    audit.to_csv(OUT_CSV, index=False)

    mismatch_count = int((~master_years["year_columns_match"]).sum())
    excluded_total = sum(summary_counts[str(year)] for year in EXCLUDED_YEARS)
    zip_only_1990_2022 = not any(v > 0 for v in zip_excluded_counts.values())

    feature_lines = []
    for feature in post_feature_cols:
        row = audit[(audit["audit_section"] == "post_aliyah_feature_coverage") & (audit["feature"] == feature)].iloc[0]
        feature_lines.append(
            f"| {feature} | {int(row['covered_rows']):,} | {int(row['aliyah_year_min']) if row['aliyah_year_min'] != '' else ''}-"
            f"{int(row['aliyah_year_max']) if row['aliyah_year_max'] != '' else ''} | "
            f"{'YES' if row['excluded_years_appear'] else 'NO'} | "
            f"{int(row['excluded_rows_2023']):,} | {int(row['excluded_rows_2024']):,} | {int(row['excluded_rows_2025']):,} |"
        )

    by_year_lines = [
        f"| {int(row['aliyah_year'])} | {int(row['row_count']):,} | {cohort_label(int(row['aliyah_year']))} |"
        for _, row in by_year.iterrows()
    ]

    md = f"""# Cohort Integrity Report

Build timestamp: {datetime.now().isoformat(timespec="seconds")}

## Bottom Line

Should the final modeling dataset remain restricted to the 1990-2022 cohort?

**YES.**

The thesis cohort definition previously excluded Aliyah years 2023-2025. The current `master_analysis_dataset.csv` is a broad consolidated source with `{len(master_years):,}` rows and includes `{excluded_total:,}` rows from 2023-2025. Therefore it should not be used unfiltered for modeling.

## Cohort Row Counts

- 1990-2022: `{summary_counts['1990-2022']:,}`
- 2023: `{summary_counts['2023']:,}`
- 2024: `{summary_counts['2024']:,}`
- 2025: `{summary_counts['2025']:,}`

The original Hebrew Aliyah-year column and ZIP-derived `aliyah_year` disagree in `{mismatch_count:,}` rows.

## Row Count By Aliyah Year

| Aliyah year | Rows | Cohort |
| --- | ---: | --- |
{chr(10).join(by_year_lines)}

## Post-Aliyah Feature Build Scope

The post-Aliyah ZIP table `all_features_by_id.csv.zip` has `{len(zip_features):,}` rows with Aliyah years `{int(zip_features['aliyah_year'].min())}-{int(zip_features['aliyah_year'].max())}`.

Was it built only on the approved analytical cohort 1990-2022?

**{'YES' if zip_only_1990_2022 else 'NO'}**. It includes:

- 2023 rows: `{zip_excluded_counts[2023]:,}`
- 2024 rows: `{zip_excluded_counts[2024]:,}`
- 2025 rows: `{zip_excluded_counts[2025]:,}`

## Post-Aliyah Feature Coverage

| Feature | Rows covered | Aliyah year range covered | Excluded years appear | 2023 covered | 2024 covered | 2025 covered |
| --- | ---: | --- | --- | ---: | ---: | ---: |
{chr(10).join(feature_lines)}

## Modeling Dataset Recommendation

Use `master_analysis_dataset.csv` only after filtering to `aliyah_year` or `שנת עליה` between 1990 and 2022.

Recommended scope:

- Correlation analysis: 1990-2022 only
- Propensity score modeling: 1990-2022 only
- Hazard modeling: 1990-2022 only

## Justification

The pre-Aliyah feature-engineering work and historical-source validation were built on `data/processed/immigrants_clean_pre_2023.csv`, which has `{len(pre_2023_years):,}` rows and Aliyah years `{int(pre_2023_years['aliyah_year'].min())}-{int(pre_2023_years['aliyah_year'].max())}`. The current master includes newer 2023-2025 rows because it was anchored to the full original dataset and ZIP feature file. Including those rows in models would violate the established thesis cohort definition and mix rows that were not part of the approved pre-Aliyah feature construction denominator.

The master can remain a consolidated repository-level dataset, but the final modeling dataset should be the 1990-2022 filtered analytical cohort.
"""
    OUT_MD.write_text(md)

    print(f"Wrote {OUT_CSV.name} and {OUT_MD.name}")
    print(f"1990-2022 rows: {summary_counts['1990-2022']:,}")
    print(f"2023 rows: {summary_counts['2023']:,}")
    print(f"2024 rows: {summary_counts['2024']:,}")
    print(f"2025 rows: {summary_counts['2025']:,}")
    print(f"Post-Aliyah ZIP built only on 1990-2022: {'YES' if zip_only_1990_2022 else 'NO'}")


if __name__ == "__main__":
    main()
