# Hazard Model Interpretation

Generated: 2026-06-08T16:27:14

## What The Model Estimates

The Cox proportional hazards model estimates whether each covariate is associated with higher or lower departure risk over time, using administrative censoring at the end of 2022.

The model does not estimate causal effects.

## Variables Associated With Higher Departure Risk

- `Family type: elderly couple`: HR 1.571, p=0
- `Profession bucket 8`: HR 1.463, p=6.94e-12
- `Family type: single`: HR 1.394, p=0
- `Family type: couple`: HR 1.376, p=6.91e-243
- `Family type: single elderly`: HR 1.367, p=8.94e-253
- `Profession bucket 5`: HR 1.250, p=5.07e-14
- `GDP gap ratio`: HR 1.101, p=5.74e-212
- `Jewish community size`: HR 1.080, p=7.09e-165
- `Profession bucket 6`: HR 1.057, p=0.00018
- `Artist aid`: HR 1.056, p=0.0168

## Variables Associated With Lower Departure Risk

- `Voucher request`: HR 0.321, p=0
- `Family type: other`: HR 0.343, p=0
- `Family type: 6+ persons`: HR 0.381, p=0
- `Employment promotion`: HR 0.386, p=2.02e-103
- `Profession bucket 9`: HR 0.399, p=6.75e-79
- `Employment center`: HR 0.473, p=4.11e-147
- `Student Authority`: HR 0.529, p=0
- `Family type: single parent`: HR 0.623, p=0
- `Entrepreneurship`: HR 0.628, p=3.18e-295
- `Profession bucket unknown`: HR 0.721, p=1.43e-07

## Statistically Significant Results

Full results are in `cox_hazard_main_results.csv`. Because the sample is very large, statistical significance should be interpreted together with effect size and theoretical relevance.

## Results To Interpret Cautiously

Variables flagged by the proportional hazards diagnostic should be interpreted cautiously:

- `age_at_aliyah`
- `family_type_elderly_couple`
- `family_type_single_parent`
- `gdp_gap_ratio`
- `implied_employability_score`
- `profession_bucket_3`
- `profession_bucket_7`
- `unemployment_pct_at_aliyah`
- `used_employment_center_referral`
- `used_entrepreneurship_request`
- `used_income_guarantee`
- `used_student_authority`
- `used_voucher_less_courses`
- `used_voucher_request`

## What Cannot Be Concluded Causally

The model shows associations with departure risk. It cannot prove that any service, macroeconomic condition, or pre-Aliyah context variable causes departure. Service-use variables may reflect selection into support services, underlying need, or administrative eligibility.

## Main Model Counts

| horizon | event_variable | duration_variable | event_count | censored_count | departure_rate | negative_durations | zero_or_invalid_durations | minimum_duration | maximum_duration |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | event_observed_2022 | survival_duration_years_2022 | 219995 | 1408789 | 0.135067 | 0 | 0 | 0.5 | 33 |
