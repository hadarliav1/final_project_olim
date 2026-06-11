# Master Dataset Build Log: 1990-2022 Thesis Cohort

Build timestamp: 2026-06-03T00:12:19

## Cohort Definition

The analytical cohort is restricted to Aliyah years 1990-2022.

Explicitly excluded before merging:

- 2023
- 2024
- 2025

These years were excluded because they do not have sufficient follow-up time and are outside the approved thesis analytical cohort.

## Inputs

- Original base dataset: `data/unified_dataset.csv`
- Post-Aliyah ZIP features: `all_features_by_id.csv.zip` filtered to 1990-2022 before merge
- Pre-Aliyah feature bridge: `data/processed/immigrants_clean_pre_2023.csv`
- Approved pre-Aliyah feature table: `data/processed/master_pre_aliyah_feature_dataset.csv`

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
{
  "cohort_definition": "Aliyah years 1990-2022 only",
  "expected_rows": 1628784,
  "original_rows_after_pre_merge_filter": 1628784,
  "post_aliyah_rows_after_pre_merge_filter": 1628784,
  "pre_aliyah_rows": 1628784,
  "master_rows": 1628784,
  "master_unique_immigrant_ids": 1628784,
  "duplicate_immigrant_ids": 0,
  "aliyah_year_min": 1990,
  "aliyah_year_max": 2022,
  "excluded_original_rows_2023_2025_removed_before_merge": 86215,
  "excluded_post_aliyah_rows_2023_2025_removed_before_merge": 86215,
  "excluded_rows_remaining_in_master": {
    "2023": 0,
    "2024": 0,
    "2025": 0
  },
  "row_count_matches_expected": true,
  "immigrant_id_uniqueness_preserved": true,
  "removed_features_absent": true,
  "year_columns_match": true
}
```

## Outputs

- `master_analysis_dataset_1990_2022.csv`: 1,628,784 rows
- `master_dataset_quality_report_1990_2022.csv`: 101 columns audited
- `master_feature_coverage_summary_1990_2022.csv`: 65 feature columns summarized

## Modeling Use

This is the final analytical dataset for:

- Correlation and redundancy analysis
- Propensity Score Modeling
- Hazard Modeling
- Thesis tables and figures
