# Hazard Feature Preparation Report

Generated: 2026-06-08T16:26:46

Input dataset: `master_analysis_dataset_1990_2022_model_ready.csv`

Output dataset: `master_analysis_dataset_1990_2022_hazard_ready.csv`

No hazard model was run during feature-preparation steps.

## Part 1: Service Typicality Removed

Removed service-typicality summary variables:

- `mean_service_typicality_filled`

Decision: service typicality is a meta-feature derived from service-use patterns. Because individual service-use flags are already included, keeping service typicality may duplicate information and reduce interpretability.

## Part 2: Passport Strength Missingness

- Missing count: `179,909`
- Missing percent: `11.05%`
- Median used for imputation: `-0.475489`
- Departure rate when passport present: `18.82%`
- Departure rate when passport missing: `13.09%`

Missingness reflects historical passport-source availability, especially historical-origin and 1990s coverage limitations, not individual immigrant behavior. Rows were not dropped, and missing values were not replaced with zero. `passport_strength_missing_indicator` records original missingness.

## Part 3: Employability Missingness

- Missing count: `406,503`
- Missing percent: `24.96%`
- Missing among children: `406,492`
- Missing among adults: `11`
- Percent of employability missingness explained by children: `100.00%`
- Adult median used for imputation: `0.117904`

Child missingness is treated as not applicable rather than random missingness because employability is not conceptually meaningful for children at Aliyah. For children with missing employability, `implied_employability_score` is set to `0` on the normalized scale and `employability_not_applicable_indicator` is set to `1`. Adult missingness is median-imputed and marked with `employability_missing_indicator`.

## Part 4: Hazard-Ready Dataset Validation

- Row count: `1,628,784`
- Duplicate immigrant IDs: `0`
- 2023-2025 Aliyah years: `0`
- Passport missing after imputation: `0`
- Employability missing after imputation: `0`
- Service typicality columns remaining: `0`

## Part 5: Survival Structure

Main model uses administrative censoring at 2022.

Same-year departures produced zero calendar-year durations under the requested formula. These were assigned a 0.5-year duration to satisfy Cox model positivity while preserving same-year departure ordering.

Validation table written to `survival_structure_validation.csv`.

| horizon | event_variable | duration_variable | event_count | censored_count | departure_rate | negative_durations | zero_or_invalid_durations | minimum_duration | maximum_duration |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | event_observed_2022 | survival_duration_years_2022 | 219995 | 1408789 | 0.135067 | 0 | 0 | 0.5 | 33 |
| 2025 | event_observed_2025 | survival_duration_years_2025 | 296247 | 1332537 | 0.181882 | 0 | 0 | 0.5 | 36 |
