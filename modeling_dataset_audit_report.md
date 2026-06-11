# Modeling Dataset Audit Report

Generated: 2026-06-06T12:55:43

Dataset inspected: `master_analysis_dataset_1990_2022_standardized_normalized.csv`

No Propensity Score Modeling or Hazard Modeling was run.

## Outputs

- `current_modeling_dataset_columns.csv`
- `final_approved_modeling_features.csv`
- `master_analysis_dataset_1990_2022_model_ready.csv`
- `modeling_dataset_audit_report.md`

## Step 1: Current Column Inventory

- Columns in normalized dataset: `101`
- Full inventory written to `current_modeling_dataset_columns.csv`

## Step 2-3: Cross-Reference Groups

| Redundancy group | Columns physically present |
| --- | ---: |
| KEEP | 15 |
| KEEP_WITH_CAUTION | 27 |
| SUPPLEMENTARY | 29 |
| REMOVE_FROM_MODELING | 30 |

## Step 4: Explicit Answers

1. Which `REMOVE_FROM_MODELING` columns are still physically present?

- `immigrant_id`
- `original_aliyah_year`
- `birth_year`
- `origin_country_code`
- `origin_country`
- `profession_code`
- `profession_description`
- `course_without_voucher_code`
- `course_without_voucher_description`
- `voucher_course_code`
- `voucher_course_description`
- `left_israel_original`
- `original_leave_year`
- `source_file`
- `leave_year`
- `macro_window_end_year`
- `n_services_scored`
- `mean_service_typicality`
- `gdp_origin_ppp`
- `gdp_source_flag`
- `gdp_gap_absolute`
- `gdp_gap_source_flag`
- `source_consistency_status`
- `jewish_population_size`
- `jewish_community_source`
- `jewish_community_source_flag`
- `passport_strength_source`
- `passport_source_flag`
- `antisemitism_source`
- `antisemitism_source_flag`

2. Which of those would accidentally enter a model if all columns were used?

- `immigrant_id`
- `original_aliyah_year`
- `birth_year`
- `origin_country_code`
- `origin_country`
- `profession_code`
- `profession_description`
- `course_without_voucher_code`
- `course_without_voucher_description`
- `voucher_course_code`
- `voucher_course_description`
- `original_leave_year`
- `source_file`
- `macro_window_end_year`
- `n_services_scored`
- `mean_service_typicality`
- `gdp_origin_ppp`
- `gdp_source_flag`
- `gdp_gap_absolute`
- `gdp_gap_source_flag`
- `source_consistency_status`
- `jewish_population_size`
- `jewish_community_source`
- `jewish_community_source_flag`
- `passport_strength_source`
- `passport_source_flag`
- `antisemitism_source`
- `antisemitism_source_flag`

3. Final approved modeling feature list:

- `aliyah_year` (psm_and_hazard_explanatory)
- `age_at_aliyah` (psm_and_hazard_explanatory)
- `gender` (psm_and_hazard_explanatory)
- `family_type` (psm_and_hazard_explanatory)
- `profession_bucket` (psm_and_hazard_explanatory)
- `implied_employability_score` (psm_and_hazard_explanatory)
- `gdp_gap_ratio` (psm_and_hazard_explanatory)
- `jewish_population_log` (psm_and_hazard_explanatory)
- `passport_strength_score` (psm_and_hazard_explanatory)
- `antisemitism_score` (psm_and_hazard_explanatory)
- `inflation_pct_at_aliyah` (psm_and_hazard_explanatory)
- `unemployment_pct_at_aliyah` (psm_and_hazard_explanatory)
- `mean_service_typicality_filled` (hazard_explanatory_or_treatment)
- `used_voucher_less_courses` (hazard_explanatory_or_treatment)
- `used_employment_promotion` (hazard_explanatory_or_treatment)
- `used_employment_center_referral` (hazard_explanatory_or_treatment)
- `used_voucher_request` (hazard_explanatory_or_treatment)
- `used_supplementary_courses_aid` (hazard_explanatory_or_treatment)
- `used_income_guarantee` (hazard_explanatory_or_treatment)
- `used_artist_aid` (hazard_explanatory_or_treatment)
- `used_advanced_hebrew` (hazard_explanatory_or_treatment)
- `used_entrepreneurship_request` (hazard_explanatory_or_treatment)
- `used_student_authority` (hazard_explanatory_or_treatment)
- `left_israel_original` (outcome_survival)
- `leave_year` (outcome_survival)

## Step 5: Model-Ready Dataset

Because removed and supplementary/administrative fields are still physically present in the normalized dataset, a stricter model-ready dataset was created.

- Model-ready dataset: `master_analysis_dataset_1990_2022_model_ready.csv`
- Input rows: `1,628,784`
- Output rows: `1,628,784`
- Row count preserved: `True`
- Model-ready columns: `25`

## Columns Excluded From Model-Ready Dataset

The model-ready dataset excludes IDs, duplicate variables, source fields, audit/provenance fields, administrative metadata, removed variables, and supplementary variables not part of the primary modeling specification.

`num_services_used` is intentionally excluded from the primary model-ready dataset because it is a supplementary service-intensity alternative to the individual service flags.

## Final Status

- Is the normalized dataset itself truly model-ready if all columns are used? **No.**
- Is the new model-ready dataset truly model-ready? **Yes.**
