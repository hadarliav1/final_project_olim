# Normalization Report

Generated: 2026-06-06T12:14:38

Input dataset: `master_analysis_dataset_1990_2022_standardized.csv`

Output dataset: `master_analysis_dataset_1990_2022_standardized_normalized.csv`

## Method

Z-score standardization was applied only to approved continuous modeling features:

`z = (x - mean) / std`

Population standard deviation (`ddof = 0`) was used consistently for transformation and validation. Missing values were preserved as missing.

## Row Validation

- Input rows: `1,628,784`
- Output rows: `1,628,784`
- Row count preserved: `True`

## Features Normalized

- `age_at_aliyah`
- `implied_employability_score`
- `gdp_gap_ratio`
- `passport_strength_score`
- `antisemitism_score`
- `jewish_population_log`
- `inflation_pct_at_aliyah`
- `unemployment_pct_at_aliyah`
- `mean_service_typicality_filled`
- `num_services_used`

## Requested Features Not Found

- None

## Intentionally Left Unchanged

- immigrant_id
- aliyah_year
- leave_year
- left_israel_original
- original_leave_year
- binary service-use flags
- categorical variables
- administrative/source fields
- survival/date/year variables

## Validation Summary

Full validation table: `normalization_summary.csv`

- Normalized means approximately zero: `True`
- Normalized standard deviations approximately one: `True`
- Validation passed: `True`

## Modeling Recommendation

1. Which features were normalized?

- `age_at_aliyah`
- `implied_employability_score`
- `gdp_gap_ratio`
- `passport_strength_score`
- `antisemitism_score`
- `jewish_population_log`
- `inflation_pct_at_aliyah`
- `unemployment_pct_at_aliyah`
- `mean_service_typicality_filled`
- `num_services_used`

2. Which features were intentionally left unchanged?

ID fields, categorical variables, binary service flags, administrative/source fields, outcome variables, date/year variables, and survival variables were intentionally left unchanged.

3. Is the normalized dataset now recommended for Propensity Score Modeling?

Yes. Use `master_analysis_dataset_1990_2022_standardized_normalized.csv` for propensity score modeling when continuous covariates should be on comparable scales.

4. Is the normalized dataset now recommended for Hazard Modeling?

Yes. Use `master_analysis_dataset_1990_2022_standardized_normalized.csv` for hazard modeling when continuous covariates should be on comparable scales.
