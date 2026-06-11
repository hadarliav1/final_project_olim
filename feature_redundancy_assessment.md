# Feature Redundancy Assessment

Generated: 2026-06-05T09:43:20

Dataset: `master_analysis_dataset_1990_2022_standardized.csv`

No propensity score models or hazard models were run.

## Feature Space Summary

- Total columns reviewed: `101`
- Numeric nonconstant columns in correlation matrices: `85`
- High-correlation pairs with `|r| >= 0.70`: `336`
- High-correlation pairs with `|r| >= 0.85`: `183`
- Candidate features with VIF `> 5`: `28`
- Candidate features with VIF `> 10`: `22`

## Redundancy Decisions

| Decision | Count |
| --- | ---: |
| KEEP | 15 |
| KEEP_WITH_CAUTION | 27 |
| SUPPLEMENTARY | 29 |
| REMOVE_FROM_MODELING | 30 |

## Most Important Redundancy Findings

- `original_aliyah_year` and `aliyah_year`: pearson r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_courses_without_vouchers_original` and `used_voucher_less_courses`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `jewish_population_size` and `jewish_population_log`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `gdp_missing_flag` and `gdp_gap_missing_flag`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `mean_service_typicality` and `mean_service_typicality_filled`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `original_leave_year` and `leave_year`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_student_authority_original` and `used_student_authority`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_entrepreneurship_request_original` and `used_entrepreneurship_request`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_advanced_hebrew_original` and `used_advanced_hebrew`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_artist_aid_original` and `used_artist_aid`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_income_guarantee_original` and `used_income_guarantee`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_supplementary_courses_aid_original` and `used_supplementary_courses_aid`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_employment_center_referral_original` and `used_employment_center_referral`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_employment_promotion_original` and `used_employment_promotion`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_voucher_request_original` and `used_voucher_request`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `original_aliyah_year` and `aliyah_year`: spearman r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_artist_aid_original` and `used_artist_aid`: pearson r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_employment_promotion_original` and `used_employment_promotion`: pearson r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_employment_center_referral_original` and `used_employment_center_referral`: pearson r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.
- `used_voucher_request_original` and `used_voucher_request`: pearson r = 1.000. Near-duplicate or deterministic construct overlap; do not include both without a strong design reason.

## Top VIF Diagnostics

- `used_artist_aid_original`: VIF = 2.64e+18, flag `>10`
- `used_artist_aid`: VIF = 2.64e+18, flag `>10`
- `used_entrepreneurship_request_original`: VIF = 2.07e+18, flag `>10`
- `used_entrepreneurship_request`: VIF = 2.06e+18, flag `>10`
- `used_advanced_hebrew`: VIF = 2.82e+17, flag `>10`
- `used_advanced_hebrew_original`: VIF = 2.81e+17, flag `>10`
- `used_voucher_request_original`: VIF = 2.87e+16, flag `>10`
- `used_voucher_request`: VIF = 2.83e+16, flag `>10`
- `num_services_used`: VIF = 1.28e+14, flag `>10`
- `gdp_origin_ppp`: VIF = 3.26e+02, flag `>10`
- `gdp_gap_absolute`: VIF = 2.33e+02, flag `>10`
- `aliyah_year`: VIF = 8.59e+01, flag `>10`
- `avg_unemployment_pct_first5yr`: VIF = 6.99e+01, flag `>10`
- `avg_inflation_pct_first5yr`: VIF = 6.19e+01, flag `>10`
- `gdp_gap_ratio`: VIF = 4.92e+01, flag `>10`
- `unemployment_pct_at_window_end`: VIF = 4.50e+01, flag `>10`
- `unemployment_pct_at_aliyah`: VIF = 3.00e+01, flag `>10`
- `inflation_pct_at_aliyah`: VIF = 2.71e+01, flag `>10`
- `implied_employability_score`: VIF = 2.38e+01, flag `>10`
- `inflation_pct_at_window_end`: VIF = 2.04e+01, flag `>10`

## Features Recommended For Removal From Modeling

- `immigrant_id`: Not an explanatory modeling feature.
- `original_aliyah_year`: Not an explanatory modeling feature.
- `birth_year`: Redundant with clearer transformed or aligned construct.
- `origin_country_code`: Not an explanatory modeling feature.
- `origin_country`: Not an explanatory modeling feature.
- `profession_code`: Not an explanatory modeling feature.
- `profession_description`: Not an explanatory modeling feature.
- `course_without_voucher_code`: Not an explanatory modeling feature.
- `course_without_voucher_description`: Not an explanatory modeling feature.
- `voucher_course_code`: Not an explanatory modeling feature.
- `voucher_course_description`: Not an explanatory modeling feature.
- `left_israel_original`: Not an explanatory modeling feature.
- `original_leave_year`: Not an explanatory modeling feature.
- `source_file`: Not an explanatory modeling feature.
- `leave_year`: Not an explanatory modeling feature.
- `macro_window_end_year`: Redundant with clearer transformed or aligned construct.
- `n_services_scored`: Redundant with clearer transformed or aligned construct.
- `mean_service_typicality`: Redundant with clearer transformed or aligned construct.
- `gdp_origin_ppp`: Redundant with clearer transformed or aligned construct.
- `gdp_source_flag`: Not an explanatory modeling feature.
- `gdp_gap_absolute`: Redundant with clearer transformed or aligned construct.
- `gdp_gap_source_flag`: Not an explanatory modeling feature.
- `source_consistency_status`: Not an explanatory modeling feature.
- `jewish_population_size`: Redundant with clearer transformed or aligned construct.
- `jewish_community_source`: Not an explanatory modeling feature.
- `jewish_community_source_flag`: Not an explanatory modeling feature.
- `passport_strength_source`: Not an explanatory modeling feature.
- `passport_source_flag`: Not an explanatory modeling feature.
- `antisemitism_source`: Not an explanatory modeling feature.
- `antisemitism_source_flag`: Not an explanatory modeling feature.

## Features To Keep With Caution

- `aliyah_year`: High multicollinearity diagnostic: VIF 85.93.
- `inflation_pct_at_aliyah`: High multicollinearity diagnostic: VIF 27.11.
- `unemployment_pct_at_aliyah`: High multicollinearity diagnostic: VIF 29.98.
- `avg_inflation_pct_first5yr`: Potentially post-treatment/follow-up-window macro construct; reserve for hazard sensitivity models.
- `avg_unemployment_pct_first5yr`: Potentially post-treatment/follow-up-window macro construct; reserve for hazard sensitivity models.
- `inflation_pct_at_window_end`: Potentially post-treatment/follow-up-window macro construct; reserve for hazard sensitivity models.
- `unemployment_pct_at_window_end`: Potentially post-treatment/follow-up-window macro construct; reserve for hazard sensitivity models.
- `inflation_trend_improving`: Potentially post-treatment/follow-up-window macro construct; reserve for hazard sensitivity models.
- `unemployment_trend_improving`: Potentially post-treatment/follow-up-window macro construct; reserve for hazard sensitivity models.
- `age_at_aliyah`: High pairwise correlation with: birth_year, emp_weight_age Core thesis construct or important confounder/treatment descriptor.
- `profession_bucket`: High pairwise correlation with: emp_weight_profession, profession_code Core thesis construct or important confounder/treatment descriptor.
- `emp_weight_profession`: High multicollinearity diagnostic: VIF 10.75.
- `implied_employability_score`: Coverage concern: 25.0% missing; retain with imputation/missingness sensitivity because it is a core employability confounder.
- `mean_service_typicality_filled`: High multicollinearity diagnostic: VIF 10.33. Core thesis construct or important confounder/treatment descriptor.
- `used_voucher_less_courses`: High pairwise correlation with: used_courses_without_vouchers_original
- `used_employment_promotion`: High pairwise correlation with: used_employment_promotion_original
- `used_employment_center_referral`: High pairwise correlation with: used_employment_center_referral_original
- `used_voucher_request`: High multicollinearity diagnostic: VIF 28311028084983100.00.
- `used_supplementary_courses_aid`: High pairwise correlation with: used_supplementary_courses_aid_original
- `used_income_guarantee`: High pairwise correlation with: n_services_scored, num_services_used, used_income_guarantee_original
- `used_artist_aid`: High multicollinearity diagnostic: VIF 2636595946829765632.00.
- `used_advanced_hebrew`: High multicollinearity diagnostic: VIF 282289357483909664.00.
- `used_entrepreneurship_request`: High multicollinearity diagnostic: VIF 2062902645908000000.00.
- `used_student_authority`: High pairwise correlation with: used_student_authority_original
- `gdp_gap_ratio`: High multicollinearity diagnostic: VIF 49.23. Core thesis construct or important confounder/treatment descriptor.
- `jewish_population_log`: High pairwise correlation with: jewish_population_size Core thesis construct or important confounder/treatment descriptor.
- `passport_strength_score`: High pairwise correlation with: aliyah_year, antisemitism_approximation_flag, artist_aid_latest_execution_year, avg_inflation_pct_first5yr, avg_unemployment_pct_first5yr... Core thesis construct or important confounder/treatment descriptor.

## Supplementary Features

- `used_courses_without_vouchers_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `courses_without_vouchers_assistance_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_employment_promotion_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `employment_promotion_last_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_employment_center_referral_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `employment_center_latest_assistance_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_voucher_request_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `voucher_request_last_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_supplementary_courses_aid_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `supplementary_courses_aid_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_income_guarantee_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `income_guarantee_assistance_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_artist_aid_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `artist_aid_latest_execution_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_advanced_hebrew_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `advanced_hebrew_execution_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_entrepreneurship_request_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `entrepreneurship_request_last_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `used_student_authority_original`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `student_authority_last_assistance_year`: Original administrative/service timing field; useful for audit/description but not primary modeling.
- `emp_weight_age`: Coverage concern: 25.0% missing.
- `num_services_used`: Service-intensity summary is highly redundant with individual service-use indicators; use as an alternative hazard specification, not together with all service flags.
- `gdp_missing_flag`: Missingness/provenance indicator; use in sensitivity checks rather than core models.
- `gdp_gap_missing_flag`: Missingness/provenance indicator; use in sensitivity checks rather than core models.
- `jewish_community_missing_flag`: Missingness/provenance indicator; use in sensitivity checks rather than core models.
- `jewish_community_approximation_flag`: Missingness/provenance indicator; use in sensitivity checks rather than core models.
- `antisemitism_missing_flag`: Missingness/provenance indicator; use in sensitivity checks rather than core models.
- `antisemitism_approximation_flag`: Missingness/provenance indicator; use in sensitivity checks rather than core models.
- `passport_strength_missing_flag`: Missingness/provenance indicator; use in sensitivity checks rather than core models.

## Executive Summary

1. Redundant features: duplicate original/standardized service flags, Aliyah-year duplicates, raw/log Jewish community size variants, GDP level/gap variants, service count variants, and overlapping macro-window features.
2. Unique information: `gdp_gap_ratio`, `jewish_population_log`, `passport_strength_score`, `antisemitism_score`, baseline demographics, employability score, service-use indicators, and `mean_service_typicality_filled`.
3. Features to remove: administrative/source fields, ID fields, outcome fields when modeling predictors, duplicate code/description fields, and redundant raw variants.
4. Features that should definitely remain: core pre-Aliyah context features, baseline demographics, employability score, and standardized post-Aliyah service-use variables.
5. Final thesis feature set: use the recommendations in `final_modeling_feature_set.md`.
