# Final Modeling Feature Set

Generated: 2026-06-05T09:43:20

Dataset: `master_analysis_dataset_1990_2022_standardized.csv`

No propensity score or hazard models were run in this phase.

## A. Recommended Features For Propensity Score Modeling

Purpose: estimate service-selection propensity using baseline and pre-treatment covariates.

- `aliyah_year`: Temporal; High multicollinearity diagnostic: VIF 85.93.
- `age_at_aliyah`: Demographic; High pairwise correlation with: birth_year, emp_weight_age Core thesis construct or important confounder/treatment descriptor.
- `gender`: Demographic; Adequate coverage and no severe redundancy flag. Core thesis construct or important confounder/treatment descriptor.
- `family_type`: Demographic; Adequate coverage and no severe redundancy flag. Core thesis construct or important confounder/treatment descriptor.
- `profession_bucket`: Demographic; High pairwise correlation with: emp_weight_profession, profession_code Core thesis construct or important confounder/treatment descriptor.
- `implied_employability_score`: Demographic; Coverage concern: 25.0% missing; retain with imputation/missingness sensitivity because it is a core employability confounder.
- `gdp_gap_ratio`: Economic; High multicollinearity diagnostic: VIF 49.23. Core thesis construct or important confounder/treatment descriptor.
- `jewish_population_log`: Community; High pairwise correlation with: jewish_population_size Core thesis construct or important confounder/treatment descriptor.
- `passport_strength_score`: Mobility; High pairwise correlation with: aliyah_year, antisemitism_approximation_flag, artist_aid_latest_execution_year, avg_inflation_pct_first5yr, avg_unemployment_pct_first5yr... Core thesis construct or important confounder/treatment descriptor.
- `antisemitism_score`: Social Risk; Adequate coverage and no severe redundancy flag. Core thesis construct or important confounder/treatment descriptor.
- `inflation_pct_at_aliyah`: Economic; High multicollinearity diagnostic: VIF 27.11.
- `unemployment_pct_at_aliyah`: Economic; High multicollinearity diagnostic: VIF 29.98.

Do not include outcome variables, leave years, post-treatment service intensity, or follow-up-window macro outcomes in the propensity score model.

## B. Recommended Features For Hazard Modeling

Purpose: model departure risk using baseline context plus post-Aliyah service exposure/timing variables.

- `aliyah_year`: Temporal; High multicollinearity diagnostic: VIF 85.93.
- `age_at_aliyah`: Demographic; High pairwise correlation with: birth_year, emp_weight_age Core thesis construct or important confounder/treatment descriptor.
- `gender`: Demographic; Adequate coverage and no severe redundancy flag. Core thesis construct or important confounder/treatment descriptor.
- `family_type`: Demographic; Adequate coverage and no severe redundancy flag. Core thesis construct or important confounder/treatment descriptor.
- `profession_bucket`: Demographic; High pairwise correlation with: emp_weight_profession, profession_code Core thesis construct or important confounder/treatment descriptor.
- `implied_employability_score`: Demographic; Coverage concern: 25.0% missing; retain with imputation/missingness sensitivity because it is a core employability confounder.
- `gdp_gap_ratio`: Economic; High multicollinearity diagnostic: VIF 49.23. Core thesis construct or important confounder/treatment descriptor.
- `jewish_population_log`: Community; High pairwise correlation with: jewish_population_size Core thesis construct or important confounder/treatment descriptor.
- `passport_strength_score`: Mobility; High pairwise correlation with: aliyah_year, antisemitism_approximation_flag, artist_aid_latest_execution_year, avg_inflation_pct_first5yr, avg_unemployment_pct_first5yr... Core thesis construct or important confounder/treatment descriptor.
- `antisemitism_score`: Social Risk; Adequate coverage and no severe redundancy flag. Core thesis construct or important confounder/treatment descriptor.
- `inflation_pct_at_aliyah`: Economic; High multicollinearity diagnostic: VIF 27.11.
- `unemployment_pct_at_aliyah`: Economic; High multicollinearity diagnostic: VIF 29.98.
- `mean_service_typicality_filled`: Integration; High multicollinearity diagnostic: VIF 10.33. Core thesis construct or important confounder/treatment descriptor.
- `used_voucher_less_courses`: Services; High pairwise correlation with: used_courses_without_vouchers_original
- `used_employment_promotion`: Services; High pairwise correlation with: used_employment_promotion_original
- `used_employment_center_referral`: Services; High pairwise correlation with: used_employment_center_referral_original
- `used_voucher_request`: Services; High multicollinearity diagnostic: VIF 28311028084983100.00.
- `used_supplementary_courses_aid`: Services; High pairwise correlation with: used_supplementary_courses_aid_original
- `used_income_guarantee`: Services; High pairwise correlation with: n_services_scored, num_services_used, used_income_guarantee_original
- `used_artist_aid`: Services; High multicollinearity diagnostic: VIF 2636595946829765632.00.
- `used_advanced_hebrew`: Services; High multicollinearity diagnostic: VIF 282289357483909664.00.
- `used_entrepreneurship_request`: Services; High multicollinearity diagnostic: VIF 2062902645908000000.00.
- `used_student_authority`: Services; High pairwise correlation with: used_student_authority_original

Use `num_services_used` only as an alternative service-intensity specification. It should not be entered together with all individual service-use flags because it is a direct summary of them.

## Features Excluded From Core Models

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

## Supplementary / Sensitivity Features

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
