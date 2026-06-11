# Pre-Modeling Assessment

Generated: 2026-06-06T13:03:42

Dataset: `master_analysis_dataset_1990_2022_model_ready.csv`

No Propensity Score Modeling or Hazard Modeling was run.

## 1. Is the dataset ready for Propensity Score Modeling?

Yes, with preprocessing. The dataset contains approved covariates and treatment-related fields only, but categorical variables still require encoding and missing continuous values require an explicit handling plan.

## 2. Is the dataset ready for Hazard Modeling?

Not fully yet. The event indicator and leave year are present, but `survival_duration_years` must be derived and the follow-up/censoring horizon must be explicitly chosen because some observed departures occur in 2023-2025.

## 3. Which Variables Require Caution?

Missingness caution:

- `implied_employability_score`
- `passport_strength_score`

Skewness caution:

- `gdp_gap_ratio`
- `passport_strength_score`
- `jewish_population_log`
- `mean_service_typicality_filled`

Other caution:

- `implied_employability_score` has substantial missingness.
- `gdp_gap_ratio` has residual missingness and should be handled before modeling.
- `passport_strength_score` has coverage limitations inherited from source availability.
- `aliyah_year`, `inflation_pct_at_aliyah`, and `unemployment_pct_at_aliyah` are conceptually related and should be monitored for collinearity.

## 4. Which Variables Are Strongest Theoretically?

- `gdp_gap_ratio`
- `jewish_population_log`
- `passport_strength_score`
- `antisemitism_score`
- `age_at_aliyah`
- `implied_employability_score`
- standardized service-use indicators
- `mean_service_typicality_filled`

## 5. Remaining Risks Before Modeling

- Missingness handling must be specified.
- Categorical encoding must be performed consistently.
- Survival duration must be derived explicitly for hazard modeling, and departures after 2022 need a censoring/follow-up rule.
- Service flags may be correlated with overall service intensity; avoid adding `num_services_used` to the same primary model unless using it as an alternative specification.
- Macro variables may remain correlated with Aliyah year and should be monitored in model diagnostics.
