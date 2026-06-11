from __future__ import annotations

import json
import zipfile
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROCESSED = DATA / "processed"

ORIGINAL = DATA / "unified_dataset.csv"
ALL_FEATURES_ZIP = ROOT / "all_features_by_id.csv.zip"
ALL_FEATURES_MEMBER = "all_features_by_id.csv"
ID_BRIDGE = PROCESSED / "immigrants_clean_pre_2023.csv"
PRE_ALIYAH_MASTER = PROCESSED / "master_pre_aliyah_feature_dataset.csv"

OUT_MASTER = ROOT / "master_analysis_dataset_1990_2022.csv"
OUT_QUALITY = ROOT / "master_dataset_quality_report_1990_2022.csv"
OUT_COVERAGE = ROOT / "master_feature_coverage_summary_1990_2022.csv"
OUT_LOG = ROOT / "master_dataset_build_log_1990_2022.md"

COHORT_START = 1990
COHORT_END = 2022
EXPECTED_ROWS = 1_628_784

REMOVED_PATTERNS = (
    "jewish_share",
    "jewish_rarity",
    "non_jewish_probability",
    "total_population",
    "jewish_population_share",
    "democracy",
    "freedom",
)

PRE_FEATURE_COLUMNS = [
    "gdp_origin_ppp",
    "gdp_source_flag",
    "gdp_missing_flag",
    "gdp_gap_ratio",
    "gdp_gap_absolute",
    "gdp_gap_source_flag",
    "source_consistency_status",
    "gdp_gap_missing_flag",
    "jewish_population_size",
    "jewish_population_log",
    "jewish_community_source",
    "jewish_community_source_flag",
    "jewish_community_missing_flag",
    "jewish_community_approximation_flag",
    "passport_strength_score",
    "passport_strength_source",
    "passport_source_flag",
    "passport_strength_missing_flag",
    "antisemitism_score",
    "antisemitism_source",
    "antisemitism_source_flag",
    "antisemitism_missing_flag",
    "antisemitism_approximation_flag",
]


def read_all_features() -> pd.DataFrame:
    with zipfile.ZipFile(ALL_FEATURES_ZIP) as zf:
        with zf.open(ALL_FEATURES_MEMBER) as fh:
            return pd.read_csv(fh)


def assert_unique(df: pd.DataFrame, key: str, label: str) -> None:
    duplicates = int(df[key].duplicated().sum())
    if duplicates:
        raise ValueError(f"{label} has {duplicates:,} duplicate {key} values.")


def assert_removed_features_absent(columns: list[str]) -> None:
    bad = [c for c in columns if any(pattern in c.lower() for pattern in REMOVED_PATTERNS)]
    if bad:
        raise ValueError(f"Removed/appendix-only feature columns remain in master dataset: {bad}")


def load_base_original_cohort() -> pd.DataFrame:
    original = pd.read_csv(ORIGINAL).rename(columns={"person_id": "immigrant_id"})
    original = original[original["שנת עליה"].between(COHORT_START, COHORT_END)].copy()
    assert_unique(original, "immigrant_id", "Filtered original cohort")
    return original


def load_post_aliyah_features() -> pd.DataFrame:
    features = read_all_features().rename(columns={"id": "immigrant_id"})
    features = features[features["aliyah_year"].between(COHORT_START, COHORT_END)].copy()
    assert_unique(features, "immigrant_id", "Filtered post-Aliyah ZIP features")
    return features


def load_pre_aliyah_features() -> pd.DataFrame:
    bridge = pd.read_csv(ID_BRIDGE, usecols=["immigrant_id", "person_id"])
    assert_unique(bridge, "immigrant_id", "Pre-Aliyah ID bridge hashed immigrant_id")
    assert_unique(bridge, "person_id", "Pre-Aliyah ID bridge person_id")

    pre = pd.read_csv(PRE_ALIYAH_MASTER, usecols=["immigrant_id", *PRE_FEATURE_COLUMNS])
    assert_unique(pre, "immigrant_id", "Pre-Aliyah master")

    pre = pre.merge(bridge, on="immigrant_id", how="left", validate="one_to_one")
    if pre["person_id"].isna().any():
        raise ValueError("Some pre-Aliyah feature rows could not be mapped to original/ZIP IDs.")

    pre = pre.drop(columns=["immigrant_id"]).rename(columns={"person_id": "immigrant_id"})
    pre["immigrant_id"] = pre["immigrant_id"].astype("int64")
    assert_unique(pre, "immigrant_id", "Mapped pre-Aliyah features")
    return pre


def build_master_dataset() -> tuple[pd.DataFrame, dict]:
    original = load_base_original_cohort()
    post = load_post_aliyah_features()
    pre = load_pre_aliyah_features()

    excluded_original_rows = int(pd.read_csv(ORIGINAL, usecols=["שנת עליה"])["שנת עליה"].isin([2023, 2024, 2025]).sum())
    excluded_post_rows = int(read_all_features()["aliyah_year"].isin([2023, 2024, 2025]).sum())

    if len(original) != EXPECTED_ROWS:
        raise ValueError(f"Filtered original cohort has {len(original):,} rows, expected {EXPECTED_ROWS:,}.")
    if len(post) != EXPECTED_ROWS:
        raise ValueError(f"Filtered post-Aliyah features have {len(post):,} rows, expected {EXPECTED_ROWS:,}.")
    if len(pre) != EXPECTED_ROWS:
        raise ValueError(f"Mapped pre-Aliyah features have {len(pre):,} rows, expected {EXPECTED_ROWS:,}.")

    master = original.merge(post, on="immigrant_id", how="left", validate="one_to_one")
    master = master.merge(pre, on="immigrant_id", how="left", validate="one_to_one")

    assert_removed_features_absent(list(master.columns))

    excluded_in_master = {
        str(year): int(master["שנת עליה"].eq(year).sum()) for year in [2023, 2024, 2025]
    }
    if any(excluded_in_master.values()):
        raise ValueError(f"Excluded years remain in master: {excluded_in_master}")

    master.to_csv(OUT_MASTER, index=False)

    validation = {
        "cohort_definition": "Aliyah years 1990-2022 only",
        "expected_rows": EXPECTED_ROWS,
        "original_rows_after_pre_merge_filter": len(original),
        "post_aliyah_rows_after_pre_merge_filter": len(post),
        "pre_aliyah_rows": len(pre),
        "master_rows": len(master),
        "master_unique_immigrant_ids": int(master["immigrant_id"].nunique()),
        "duplicate_immigrant_ids": int(len(master) - master["immigrant_id"].nunique()),
        "aliyah_year_min": int(master["שנת עליה"].min()),
        "aliyah_year_max": int(master["שנת עליה"].max()),
        "excluded_original_rows_2023_2025_removed_before_merge": excluded_original_rows,
        "excluded_post_aliyah_rows_2023_2025_removed_before_merge": excluded_post_rows,
        "excluded_rows_remaining_in_master": excluded_in_master,
        "row_count_matches_expected": bool(len(master) == EXPECTED_ROWS),
        "immigrant_id_uniqueness_preserved": bool(master["immigrant_id"].nunique() == EXPECTED_ROWS),
        "removed_features_absent": True,
        "year_columns_match": bool(master["שנת עליה"].eq(master["aliyah_year"]).all()),
    }
    return master, validation


def original_columns() -> set[str]:
    return set(pd.read_csv(ORIGINAL, nrows=0).rename(columns={"person_id": "immigrant_id"}).columns)


def feature_columns(master: pd.DataFrame) -> list[str]:
    originals = original_columns()
    return [c for c in master.columns if c not in originals and c != "immigrant_id"]


def build_quality_report(master: pd.DataFrame) -> pd.DataFrame:
    total = len(master)
    rows = []
    for col in master.columns:
        missing = int(master[col].isna().sum())
        rows.append(
            {
                "column": col,
                "missing_count": missing,
                "missing_percentage": missing / total * 100,
                "data_type": str(master[col].dtype),
                "distinct_value_count": int(master[col].nunique(dropna=True)),
            }
        )
    report = pd.DataFrame(rows)
    report.to_csv(OUT_QUALITY, index=False)
    return report


def build_coverage_summary(master: pd.DataFrame) -> pd.DataFrame:
    total = len(master)
    rows = []
    for col in feature_columns(master):
        missing = int(master[col].isna().sum())
        rows.append(
            {
                "feature": col,
                "covered_rows": total - missing,
                "missing_rows": missing,
                "coverage_percentage": (total - missing) / total * 100,
            }
        )
    coverage = pd.DataFrame(rows)
    coverage.to_csv(OUT_COVERAGE, index=False)
    return coverage


def write_log(validation: dict, quality: pd.DataFrame, coverage: pd.DataFrame) -> None:
    payload = json.dumps(validation, indent=2, ensure_ascii=False)
    md = f"""# Master Dataset Build Log: 1990-2022 Thesis Cohort

Build timestamp: {datetime.now().isoformat(timespec="seconds")}

## Cohort Definition

The analytical cohort is restricted to Aliyah years 1990-2022.

Explicitly excluded before merging:

- 2023
- 2024
- 2025

These years were excluded because they do not have sufficient follow-up time and are outside the approved thesis analytical cohort.

## Inputs

- Original base dataset: `{ORIGINAL.relative_to(ROOT)}`
- Post-Aliyah ZIP features: `{ALL_FEATURES_ZIP.relative_to(ROOT)}` filtered to 1990-2022 before merge
- Pre-Aliyah feature bridge: `{ID_BRIDGE.relative_to(ROOT)}`
- Approved pre-Aliyah feature table: `{PRE_ALIYAH_MASTER.relative_to(ROOT)}`

## ID Rule

The final `immigrant_id` is the integer identifier from the original dataset `person_id` and the ZIP feature table `id`. The hashed pre-Aliyah identifier was used only as a bridge to attach approved pre-Aliyah features.

## Included Features

Pre-Aliyah:

- GDP per capita PPP
- GDP Gap relative to Israel
- Jewish Community Size
- Passport Strength
- Antisemitism Environment Index

Post-Aliyah:

- All approved post-Aliyah features from `all_features_by_id.csv.zip`, filtered to the thesis cohort before merge.

## Excluded Features

- Jewish Share
- Jewish Rarity
- Non-Jewish Probability
- Democracy/Freedom feature
- Any column marked REMOVE or appendix-only by name pattern

## Validation

```json
{payload}
```

## Outputs

- `{OUT_MASTER.name}`: {validation["master_rows"]:,} rows
- `{OUT_QUALITY.name}`: {len(quality):,} columns audited
- `{OUT_COVERAGE.name}`: {len(coverage):,} feature columns summarized

## Modeling Use

This is the final analytical dataset for:

- Correlation and redundancy analysis
- Propensity Score Modeling
- Hazard Modeling
- Thesis tables and figures
"""
    OUT_LOG.write_text(md)


def main() -> None:
    master, validation = build_master_dataset()
    quality = build_quality_report(master)
    coverage = build_coverage_summary(master)
    write_log(validation, quality, coverage)
    print(json.dumps(validation, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
