# Master Dataset Build Log

Build timestamp: 2026-06-02T23:57:30

## Inputs

- Original dataset: `data/unified_dataset.csv`
- ZIP/key-authoritative post-Aliyah features: `all_features_by_id.csv.zip` (`id`)
- Pre-Aliyah feature bridge: `data/processed/immigrants_clean_pre_2023.csv` (`immigrant_id` -> `person_id`)
- Pre-Aliyah approved feature table: `data/processed/master_pre_aliyah_feature_dataset.csv`

## ID Rule

The master dataset uses the integer person ID from the ZIP file (`all_features_by_id.csv:id`) and original dataset (`data/unified_dataset.csv:person_id`). This ID is written as `immigrant_id`. No new ID was generated.

## Approved Features Included

- GDP per capita PPP
- GDP Gap relative to Israel
- Jewish Community Size
- Passport Strength
- Antisemitism Environment Index
- all approved post-Aliyah ZIP features

## Removed Features Excluded

- Jewish Share / Jewish Rarity
- non_jewish_probability
- jewish_share

## Validation

```json
{
  "original_rows": 1714999,
  "zip_feature_rows": 1714999,
  "pre_aliyah_mapped_rows": 1628784,
  "master_rows": 1714999,
  "master_unique_immigrant_ids": 1714999,
  "duplicate_immigrant_ids": 0,
  "row_count_matches_original": true,
  "immigrant_id_uniqueness_preserved": true,
  "zip_ids_all_matched": true,
  "removed_features_absent": true
}
```

## Output Files

- `master_analysis_dataset.csv`: 1,714,999 rows
- `feature_merge_inventory.csv`: 12 inventoried tables
- `master_dataset_quality_report.csv`: 101 columns audited
- `master_feature_coverage_summary.csv`: 65 feature columns summarized
- `master_feature_dictionary.csv`: 65 feature definitions

## Readiness

The row count matches the original dataset, `immigrant_id` is unique, removed Jewish Share/Jewish Rarity columns are absent, and the feature coverage report is ready for the next correlation/redundancy phase.
