# Cox Refined Model Summary

Generated: 2026-06-07T21:45:53

Dataset: `master_analysis_dataset_1990_2022_hazard_ready.csv`

Duration: `survival_duration_years_2022`

Event: `event_observed_2022`

## Baseline Review

- Baseline rows: `1,628,784`
- Baseline events: `219,995`
- Baseline C-index: `0.7175`
- Strongest baseline risk-increasing variables: family_type_זוג קשישים, profession_bucket_8.0, family_type_בודד, family_type_זוג, family_type_בודד קשיש
- Strongest baseline risk-decreasing variables: Voucher request, family_type_אחר, family_type_6+ נפשות, Employment promotion, profession_bucket_9.0
- Baseline PH violations: age_at_aliyah, family_type_זוג קשישים, family_type_חד הורי, gdp_gap_ratio, implied_employability_score, profession_bucket_3.0, profession_bucket_7.0, unemployment_pct_at_aliyah, used_employment_center_referral, used_entrepreneurship_request, used_income_guarantee, used_student_authority, used_voucher_less_courses, used_voucher_request

## Model Specifications Compared

| model | concordance_index | partial_aic | log_likelihood | ph_violations_p_lt_0_05 | interpretability |
| --- | --- | --- | --- | --- | --- |
| Model 1 - Baseline Cox | 0.717487 | 6.05885e+06 | -3.02939e+06 | 14 | High: direct hazard-ratio interpretation |
| Model 2 - Time interactions + categorical strata | 0.632915 | 4.65192e+06 | -2.32593e+06 | 9 | Medium: better PH handling, but interaction HRs require careful explanation |
| Model 3A - Reduced macro without inflation | 0.712675 | 6.06515e+06 | -3.03254e+06 | 15 | High: simpler macro specification |
| Model 3B - Reduced macro without unemployment | 0.715581 | 6.06326e+06 | -3.03159e+06 | 16 | High: simpler macro specification |
| Model 3C - Reduced macro without inflation and unemployment | 0.709549 | 6.0736e+06 | -3.03676e+06 | 16 | High: simpler macro specification |
| Model 4 - Service intensity sensitivity | 0.713381 | 6.06323e+06 | -3.03159e+06 | 9 | High for services, lower service detail |

## Recommended Thesis Model

Recommended model: `Model 2 - Time interactions + categorical strata`

Rationale: this specification keeps the theoretically important country-context and service variables, addresses important categorical non-proportionality through stratification, and models the most important continuous PH violations with log-time interactions. It is not selected by C-index. Its C-index is lower than the baseline model, so it should be presented as the assumption-corrected thesis model, with the baseline retained as a discrimination-oriented sensitivity comparison.

## Selected Model Fit

- Rows used: `1,628,784`
- Events: `219,995`
- Censored: `1,408,789`
- Concordance index: `0.6329`
- Partial AIC: `4651916.89`
- Log-likelihood: `-2325932.45`
- PH violations in diagnostic sample: `9`
- Strata: `family_type, profession_bucket`
- Time interactions: `age_at_aliyah, gdp_gap_ratio, implied_employability_score, unemployment_pct_at_aliyah`

## Baseline Versus Refined Tradeoff

The baseline model has stronger predictive discrimination (`C-index = 0.7175`) and direct hazard-ratio interpretation, but it has more PH diagnostic violations (`14`). The refined model has weaker discrimination (`C-index = 0.6329`) but better handles the main assumption concerns through stratification and explicit log-time interactions. Therefore, the refined model is better for assumption-aware thesis inference, while the baseline remains useful as a sensitivity benchmark.

## Strongest Risk-Increasing Associations

- `GDP gap ratio`: HR 1.329, 95% CI [1.316, 1.342], p=0
- `Jewish community size`: HR 1.082, 95% CI [1.076, 1.088], p=8.07e-171
- `Unemployment x log(time)`: HR 1.082, 95% CI [1.078, 1.086], p=0
- `Passport strength`: HR 1.049, 95% CI [1.041, 1.057], p=1.46e-34
- `Artist aid`: HR 1.034, 95% CI [0.989, 1.081], p=0.137
- `Antisemitism index`: HR 1.020, 95% CI [1.015, 1.024], p=1.83e-17
- `Employability x log(time)`: HR 1.006, 95% CI [1.002, 1.010], p=0.00353
- `Age x log(time)`: HR 0.990, 95% CI [0.987, 0.994], p=9.23e-08
- `Course aid`: HR 0.965, 95% CI [0.947, 0.983], p=0.000147
- `Employability score`: HR 0.953, 95% CI [0.941, 0.965], p=3.17e-14

## Strongest Risk-Decreasing Associations

- `Voucher request`: HR 0.331, 95% CI [0.313, 0.349], p=0
- `Employment promotion`: HR 0.382, 95% CI [0.351, 0.417], p=1.17e-105
- `Employment center`: HR 0.482, 95% CI [0.455, 0.510], p=3.46e-139
- `Student Authority`: HR 0.530, 95% CI [0.517, 0.543], p=0
- `Entrepreneurship`: HR 0.629, 95% CI [0.613, 0.644], p=5.81e-294
- `Unemployment at Aliyah`: HR 0.707, 95% CI [0.701, 0.714], p=0
- `Non-voucher courses`: HR 0.746, 95% CI [0.731, 0.762], p=1.18e-176
- `Income guarantee`: HR 0.754, 95% CI [0.745, 0.762], p=0
- `Passport missing`: HR 0.766, 95% CI [0.755, 0.777], p=9.37e-273
- `Inflation at Aliyah`: HR 0.768, 95% CI [0.764, 0.773], p=0

## Statistically Significant Variables

- `Age at Aliyah`: HR 0.879, p=1.6e-119
- `Employability score`: HR 0.953, p=3.17e-14
- `Child at Aliyah`: HR 0.918, p=9.03e-10
- `Employability N/A child`: HR 0.918, p=9.03e-10
- `GDP gap ratio`: HR 1.329, p=0
- `Jewish community size`: HR 1.082, p=8.07e-171
- `Passport strength`: HR 1.049, p=1.46e-34
- `Passport missing`: HR 0.766, p=9.37e-273
- `Antisemitism index`: HR 1.020, p=1.83e-17
- `Inflation at Aliyah`: HR 0.768, p=0
- `Unemployment at Aliyah`: HR 0.707, p=0
- `Non-voucher courses`: HR 0.746, p=1.18e-176
- `Employment promotion`: HR 0.382, p=1.17e-105
- `Employment center`: HR 0.482, p=3.46e-139
- `Voucher request`: HR 0.331, p=0
- `Course aid`: HR 0.965, p=0.000147
- `Income guarantee`: HR 0.754, p=0
- `Advanced Hebrew`: HR 0.793, p=2.21e-35
- `Entrepreneurship`: HR 0.629, p=5.81e-294
- `Student Authority`: HR 0.530, p=0
- `Age x log(time)`: HR 0.990, p=9.23e-08
- `GDP gap x log(time)`: HR 0.927, p=0
- `Employability x log(time)`: HR 1.006, p=0.00353
- `Unemployment x log(time)`: HR 1.082, p=0
- `Female`: HR 0.871, p=6.19e-230

## Variables With Wide Confidence Intervals

- None using CI ratio > 1.25
