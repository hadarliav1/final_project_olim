# Merge Integrity Audit

Build timestamp: 2026-06-05T09:16:50

## Certification Scope

Dataset under review: `master_analysis_dataset_1990_2022.csv`

No correlation analysis, propensity score modeling, or hazard modeling was run.

## Part 1: ID Integrity Audit

| Metric | Value |
| --- | ---: |
| Total rows | 1,628,784 |
| Unique IDs | 1,628,784 |
| Duplicate IDs | 0 |
| Missing IDs | 0 |

Result: PASS

## Part 2: Feature Merge Integrity

Full table written to `feature_merge_integrity.csv`.

| Feature table | Source row count | Eligible 1990-2022 rows | Matched rows | Unmatched rows | Match rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base immigrant table | 1,714,999 | 1,628,784 | 1,628,784 | 0 | 100.000000% |
| Post-Aliyah features | 1,714,999 | 1,628,784 | 1,628,784 | 0 | 100.000000% |
| Approved pre-Aliyah master features | 1,628,784 | 1,628,784 | 1,628,784 | 0 | 100.000000% |
| GDP per capita PPP | 1,628,784 | 1,628,784 | 1,628,784 | 0 | 100.000000% |
| GDP Gap relative to Israel | 1,628,784 | 1,628,784 | 1,628,784 | 0 | 100.000000% |
| Jewish Community Size | 1,628,784 | 1,628,784 | 1,628,784 | 0 | 100.000000% |
| Passport Strength | 1,628,784 | 1,628,784 | 1,628,784 | 0 | 100.000000% |
| Antisemitism Environment Index | 1,628,784 | 1,628,784 | 1,628,784 | 0 | 100.000000% |

## Part 3: One-to-One Join Validation

Violations found: `0`

No one-to-many joins, many-to-many joins, duplicated feature assignments, or overwritten feature values were detected under the approved merge contract.

## Part 4: Random Record Validation

Sample size: `100` immigrant IDs, deterministic seed `20260605`.

Full table written to `random_merge_validation.csv`.

| Source table | Values compared | Mismatches | Mismatch percentage |
| --- | ---: | ---: | ---: |
| base_immigrant_table | 3,500 | 0 | 0.000000% |
| post_aliyah_zip | 4,200 | 0 | 0.000000% |
| pre_aliyah_master | 2,300 | 0 | 0.000000% |

## Part 5: Feature Coverage Validation

Full feature coverage is included in `merge_integrity_summary.csv`. Coverage was compared to `master_feature_coverage_summary_1990_2022.csv` when a prior feature-level audit row existed.

Coverage degradation flags: `0`

| Approved pre-Aliyah group | Minimum coverage among group columns | Columns |
| --- | ---: | --- |
| GDP per capita PPP | 98.70% | gdp_origin_ppp, gdp_source_flag, gdp_missing_flag |
| GDP Gap relative to Israel | 98.70% | gdp_gap_ratio, gdp_gap_absolute, gdp_gap_source_flag, source_consistency_status, gdp_gap_missing_flag |
| Jewish Community Size | 99.66% | jewish_population_size, jewish_population_log, jewish_community_source, jewish_community_source_flag, jewish_community_missing_flag, jewish_community_approximation_flag |
| Passport Strength | 88.95% | passport_strength_score, passport_strength_source, passport_source_flag, passport_strength_missing_flag |
| Antisemitism Environment Index | 99.78% | antisemitism_score, antisemitism_source, antisemitism_source_flag, antisemitism_missing_flag, antisemitism_approximation_flag |

## Part 6: Post-Aliyah Feature Audit

Full post-Aliyah feature list is included in `merge_integrity_summary.csv` with `record_type = post_aliyah_feature_audit`.

- First Aliyah year in master: `1990`
- Last Aliyah year in master: `2022`
- Rows from 2023-2025 remaining: `0`
- Post-Aliyah features present: `42`

## Part 7-9: Column Standardization

- Columns translated from Hebrew/nonstandard names: `34`
- Hebrew columns remaining: `0`
- Non-standard columns remaining: `0`
- Standardized dataset: `master_analysis_dataset_1990_2022_standardized.csv`
- Translation dictionary: `column_name_translation_dictionary.csv`
- Column report: `column_standardization_report.md`

## Part 10: Final Modeling Certification

1. Does every row represent exactly one immigrant? Yes.
2. Does every immigrant have exactly one ID? Yes.
3. Were all approved pre-Aliyah features merged correctly? Yes.
4. Were all approved post-Aliyah features merged correctly? Yes.
5. Were any merge issues discovered? No.
6. How many columns were translated from Hebrew to English? `34`.
7. Are there any Hebrew columns remaining? No.
8. Is the standardized dataset now the single recommended dataset for correlation analysis, feature redundancy analysis, propensity score modeling, and hazard modeling? Yes.

## Final Status

The certified modeling dataset is `master_analysis_dataset_1990_2022_standardized.csv`.
