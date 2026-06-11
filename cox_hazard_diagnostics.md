# Cox Hazard Diagnostics

Generated: 2026-06-08T16:27:14

## Requested Diagnostics

- Hazard ratios: `cox_hazard_main_results.csv`
- 95% confidence intervals: `cox_hazard_main_results.csv`
- p-values: `cox_hazard_main_results.csv`
- Concordance index: `0.7175`
- Rows used: `1,628,784`
- Events: `219,995`
- Censored: `1,408,789`

## Proportional Hazards Assumption Test

Method: lifelines scaled Schoenfeld residual rank-transform test. For computational stability on the full 1.6M-row cohort, the PH test refits the same Cox specification on a deterministic 50,000-row diagnostic sample when the model matrix exceeds 50,000 rows. Main hazard ratios still come from the full-cohort model.

Variables violating PH assumption at p < 0.05:

- `age_at_aliyah`: test statistic 18.158, p=2.03e-05
- `family_type_elderly_couple`: test statistic 47.788, p=4.75e-12
- `family_type_single_parent`: test statistic 6.917, p=0.00854
- `gdp_gap_ratio`: test statistic 14.374, p=0.00015
- `implied_employability_score`: test statistic 15.174, p=9.81e-05
- `profession_bucket_3`: test statistic 10.047, p=0.00153
- `profession_bucket_7`: test statistic 8.528, p=0.0035
- `unemployment_pct_at_aliyah`: test statistic 73.651, p=9.32e-18
- `used_employment_center_referral`: test statistic 11.499, p=0.000696
- `used_entrepreneurship_request`: test statistic 18.239, p=1.95e-05
- `used_income_guarantee`: test statistic 34.372, p=4.55e-09
- `used_student_authority`: test statistic 24.751, p=6.52e-07
- `used_voucher_less_courses`: test statistic 9.413, p=0.00216
- `used_voucher_request`: test statistic 14.403, p=0.000148

Full PH test table:

| variable | test_statistic | p_value | -log2(p) | variable_label | violates_ph_p_lt_0_05 | diagnostic_sample_rows |
| --- | --- | --- | --- | --- | --- | --- |
| age_at_aliyah | 18.1578 | 2.03331e-05 | 15.5858 | Age at Aliyah | True | 50000 |
| antisemitism_score | 0.856451 | 0.354734 | 1.49519 | Antisemitism index | False | 50000 |
| employability_not_applicable_indicator | 0.15913 | 0.689958 | 0.535419 | Employability N/A child | False | 50000 |
| family_type_6_plus_persons | 0.754789 | 0.384964 | 1.3772 | Family type: 6+ persons | False | 50000 |
| family_type_other | 1.92232 | 0.165601 | 2.59422 | Family type: other | False | 50000 |
| family_type_single | 0.932821 | 0.334131 | 1.58151 | Family type: single | False | 50000 |
| family_type_single_elderly | 0.209203 | 0.647393 | 0.627287 | Family type: single elderly | False | 50000 |
| family_type_couple | 1.06343 | 0.302435 | 1.7253 | Family type: couple | False | 50000 |
| family_type_elderly_couple | 47.7881 | 4.74877e-12 | 37.6156 | Family type: elderly couple | True | 50000 |
| family_type_single_parent | 6.91734 | 0.00853638 | 6.87216 | Family type: single parent | True | 50000 |
| gdp_gap_ratio | 14.3742 | 0.000149842 | 12.7043 | GDP gap ratio | True | 50000 |
| gender_female | 0.198373 | 0.656038 | 0.60815 | Female | False | 50000 |
| implied_employability_score | 15.1739 | 9.80515e-05 | 13.3161 | Employability score | True | 50000 |
| inflation_pct_at_aliyah | 2.83021 | 0.0925064 | 3.4343 | Inflation at Aliyah | False | 50000 |
| is_child_at_aliyah | 0.15913 | 0.689958 | 0.535419 | Child at Aliyah | False | 50000 |
| jewish_population_log | 0.239717 | 0.62441 | 0.679434 | Jewish community size | False | 50000 |
| passport_strength_missing_indicator | 3.22478 | 0.0725315 | 3.78525 | Passport missing | False | 50000 |
| passport_strength_score | 1.61931 | 0.203187 | 2.29912 | Passport strength | False | 50000 |
| profession_bucket_1 | 0.261391 | 0.609166 | 0.715092 | Profession bucket 1 | False | 50000 |
| profession_bucket_2 | 3.52586 | 0.0604185 | 4.04887 | Profession bucket 2 | False | 50000 |
| profession_bucket_3 | 10.0471 | 0.00152589 | 9.35614 | Profession bucket 3 | True | 50000 |
| profession_bucket_4 | 3.22599 | 0.0724779 | 3.78632 | Profession bucket 4 | False | 50000 |
| profession_bucket_5 | 0.105015 | 0.745893 | 0.42296 | Profession bucket 5 | False | 50000 |
| profession_bucket_6 | 0.00169971 | 0.967114 | 0.0482415 | Profession bucket 6 | False | 50000 |
| profession_bucket_7 | 8.5277 | 0.00349782 | 8.15933 | Profession bucket 7 | True | 50000 |
| profession_bucket_8 | 0.0603129 | 0.806002 | 0.311145 | Profession bucket 8 | False | 50000 |
| profession_bucket_9 | 0.0369906 | 0.847484 | 0.238742 | Profession bucket 9 | False | 50000 |
| profession_bucket_unknown | 0.000177024 | 0.989384 | 0.0153969 | Profession bucket unknown | False | 50000 |
| unemployment_pct_at_aliyah | 73.6513 | 9.32084e-18 | 56.5742 | Unemployment at Aliyah | True | 50000 |
| used_advanced_hebrew | 2.12207 | 0.14519 | 2.78398 | Advanced Hebrew | False | 50000 |
| used_artist_aid | 3.6113 | 0.0573881 | 4.1231 | Artist aid | False | 50000 |
| used_employment_center_referral | 11.4994 | 0.000696204 | 10.4882 | Employment center | True | 50000 |
| used_employment_promotion | 0.0788023 | 0.778927 | 0.36044 | Employment promotion | False | 50000 |
| used_entrepreneurship_request | 18.2388 | 1.94865e-05 | 15.6472 | Entrepreneurship | True | 50000 |
| used_income_guarantee | 34.3719 | 4.55243e-09 | 27.7107 | Income guarantee | True | 50000 |
| used_student_authority | 24.7508 | 6.52429e-07 | 20.5477 | Student Authority | True | 50000 |
| used_supplementary_courses_aid | 0.563684 | 0.45278 | 1.14312 | Course aid | False | 50000 |
| used_voucher_less_courses | 9.41252 | 0.00215509 | 8.85804 | Non-voucher courses | True | 50000 |
| used_voucher_request | 14.4026 | 0.000147602 | 12.726 | Voucher request | True | 50000 |

## Notes

With a very large sample, small deviations can become statistically significant. Variables flagged here should be interpreted as diagnostics requiring sensitivity checks, not automatic exclusion.
