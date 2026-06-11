# Cox Refined Model Diagnostics

Generated: 2026-06-07T21:45:53

## Selected Model

`Model 2 - Time interactions + categorical strata`

## Proportional Hazards Strategy

- Categorical PH issues were addressed by stratifying on `family_type` and `profession_bucket`.
- Continuous PH issues were addressed by adding log-time interactions for: `age_at_aliyah, gdp_gap_ratio, implied_employability_score, unemployment_pct_at_aliyah`.
- Variables were not removed solely because they violated PH assumptions.

## PH Diagnostic Results

Method: lifelines scaled Schoenfeld residual rank-transform test. For computational stability on the full 1.6M-row cohort, diagnostics use a deterministic `50,000`-row sample and refit the same model specification.

Variables violating PH assumption at p < 0.05:

- `age_at_aliyah`: test statistic 256.201, p=1.16e-57
- `age_at_aliyah_log_time`: test statistic 844.160, p=1.35e-185
- `antisemitism_score`: test statistic 8.118, p=0.00438
- `employability_not_applicable_indicator`: test statistic 16.379, p=5.19e-05
- `implied_employability_score`: test statistic 56.872, p=4.65e-14
- `implied_employability_score_log_time`: test statistic 364.971, p=2.33e-81
- `is_child_at_aliyah`: test statistic 16.379, p=5.19e-05
- `unemployment_pct_at_aliyah`: test statistic 44.117, p=3.09e-11
- `unemployment_pct_at_aliyah_log_time`: test statistic 19.898, p=8.17e-06

Full selected-model PH test table:

| variable | test_statistic | p_value | -log2(p) | violates_ph_p_lt_0_05 | diagnostic_sample_rows |
| --- | --- | --- | --- | --- | --- |
| age_at_aliyah | 256.201 | 1.1553e-57 | 189.142 | True | 50000 |
| age_at_aliyah_log_time | 844.16 | 1.35274e-185 | 614.121 | True | 50000 |
| antisemitism_score | 8.11812 | 0.00438251 | 7.83403 | True | 50000 |
| employability_not_applicable_indicator | 16.3787 | 5.18653e-05 | 14.2349 | True | 50000 |
| gdp_gap_ratio | 2.18293 | 0.139548 | 2.84116 | False | 50000 |
| gdp_gap_ratio_log_time | 0.527386 | 0.467708 | 1.09632 | False | 50000 |
| gender_נקבה | 0.338719 | 0.56057 | 0.835034 | False | 50000 |
| implied_employability_score | 56.8723 | 4.65053e-14 | 44.2896 | True | 50000 |
| implied_employability_score_log_time | 364.971 | 2.32914e-81 | 267.856 | True | 50000 |
| inflation_pct_at_aliyah | 0.0329676 | 0.85592 | 0.224451 | False | 50000 |
| is_child_at_aliyah | 16.3787 | 5.18653e-05 | 14.2349 | True | 50000 |
| jewish_population_log | 0.325704 | 0.5682 | 0.815529 | False | 50000 |
| passport_strength_missing_indicator | 1.48013 | 0.223754 | 2.16001 | False | 50000 |
| passport_strength_score | 0.154787 | 0.694002 | 0.526989 | False | 50000 |
| unemployment_pct_at_aliyah | 44.1173 | 3.09271e-11 | 34.9123 | True | 50000 |
| unemployment_pct_at_aliyah_log_time | 19.8984 | 8.16685e-06 | 16.9018 | True | 50000 |
| used_advanced_hebrew | 0.103777 | 0.747343 | 0.420157 | False | 50000 |
| used_artist_aid | 0.661202 | 0.416136 | 1.26487 | False | 50000 |
| used_employment_center_referral | 0.0427949 | 0.836112 | 0.258232 | False | 50000 |
| used_employment_promotion | 0.138276 | 0.710001 | 0.494107 | False | 50000 |
| used_entrepreneurship_request | 0.722969 | 0.395172 | 1.33945 | False | 50000 |
| used_income_guarantee | 0.484326 | 0.486469 | 1.03958 | False | 50000 |
| used_student_authority | 1.27888 | 0.258107 | 1.95396 | False | 50000 |
| used_supplementary_courses_aid | 1.52107 | 0.217458 | 2.20119 | False | 50000 |
| used_voucher_less_courses | 0.691007 | 0.405822 | 1.30108 | False | 50000 |
| used_voucher_request | 0.0437535 | 0.834313 | 0.261339 | False | 50000 |

## Model Comparison

| model | concordance_index | partial_aic | log_likelihood | ph_violations_p_lt_0_05 | recommended |
| --- | --- | --- | --- | --- | --- |
| Model 1 - Baseline Cox | 0.717487 | 6.05885e+06 | -3.02939e+06 | 14 | False |
| Model 2 - Time interactions + categorical strata | 0.632915 | 4.65192e+06 | -2.32593e+06 | 9 | True |
| Model 3A - Reduced macro without inflation | 0.712675 | 6.06515e+06 | -3.03254e+06 | 15 | False |
| Model 3B - Reduced macro without unemployment | 0.715581 | 6.06326e+06 | -3.03159e+06 | 16 | False |
| Model 3C - Reduced macro without inflation and unemployment | 0.709549 | 6.0736e+06 | -3.03676e+06 | 16 | False |
| Model 4 - Service intensity sensitivity | 0.713381 | 6.06323e+06 | -3.03159e+06 | 9 | False |

## Coefficient Stability Versus Baseline

Service variables directionally stable: `10` of `10`

Pre-Aliyah country-context variables directionally stable: `7` of `7`

## Caution

Time-interaction terms indicate that the association changes over follow-up time. Main-effect hazard ratios in the refined model should be interpreted as baseline-time associations, while interaction terms indicate whether the association strengthens or weakens as follow-up time increases.
