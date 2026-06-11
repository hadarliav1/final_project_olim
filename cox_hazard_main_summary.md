# Cox Hazard Main Summary

Generated: 2026-06-08T16:27:10

Dataset: `master_analysis_dataset_1990_2022_hazard_ready.csv`

Duration: `survival_duration_years_2022`

Event: `event_observed_2022`

## Model Fit

- Cox model ran successfully: `True`
- Rows used: `1,628,784`
- Events: `219,995`
- Censored: `1,408,789`
- Concordance index: `0.7175`
- Penalizer: `0.01`

## Numeric Imputation Used Only For Remaining Non-target Covariate Missingness

- `gdp_gap_ratio`: 21,197 missing, median -0.202395
- `jewish_population_log`: 5,470 missing, median 0.234789
- `antisemitism_score`: 3,664 missing, median 0.263775

## Low-Variance Columns Dropped Before Fitting

- `employability_missing_indicator`
- `family_type_Unknown`

## Largest Hazard-Ratio Increases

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

## Largest Hazard-Ratio Decreases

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

## Statistically Significant Variables

- `Age at Aliyah`: HR 0.861, 95% CI [0.853, 0.868], p=7.99e-265
- `Child at Aliyah`: HR 0.899, 95% CI [0.876, 0.923], p=4.47e-15
- `Employability N/A child`: HR 0.899, 95% CI [0.876, 0.923], p=4.47e-15
- `GDP gap ratio`: HR 1.101, 95% CI [1.095, 1.108], p=5.74e-212
- `Jewish community size`: HR 1.080, 95% CI [1.074, 1.086], p=7.09e-165
- `Passport strength`: HR 1.054, 95% CI [1.046, 1.062], p=1.24e-42
- `Passport missing`: HR 0.745, 95% CI [0.735, 0.756], p=0
- `Antisemitism index`: HR 1.029, 95% CI [1.025, 1.034], p=1.33e-37
- `Inflation at Aliyah`: HR 0.792, 95% CI [0.788, 0.797], p=0
- `Unemployment at Aliyah`: HR 0.803, 95% CI [0.798, 0.808], p=0
- `Non-voucher courses`: HR 0.749, 95% CI [0.734, 0.765], p=1.74e-172
- `Employment promotion`: HR 0.386, 95% CI [0.354, 0.421], p=2.02e-103
- `Employment center`: HR 0.473, 95% CI [0.446, 0.500], p=4.11e-147
- `Voucher request`: HR 0.321, 95% CI [0.304, 0.339], p=0
- `Income guarantee`: HR 0.744, 95% CI [0.736, 0.753], p=0
- `Artist aid`: HR 1.056, 95% CI [1.010, 1.104], p=0.0168
- `Advanced Hebrew`: HR 0.788, 95% CI [0.759, 0.817], p=2.49e-37
- `Entrepreneurship`: HR 0.628, 95% CI [0.613, 0.644], p=3.18e-295
- `Student Authority`: HR 0.529, 95% CI [0.517, 0.542], p=0
- `Female`: HR 0.867, 95% CI [0.860, 0.874], p=8.01e-249
- `Family type: 6+ persons`: HR 0.381, 95% CI [0.365, 0.397], p=0
- `Family type: other`: HR 0.343, 95% CI [0.335, 0.351], p=0
- `Family type: single`: HR 1.394, 95% CI [1.371, 1.417], p=0
- `Family type: single elderly`: HR 1.367, 95% CI [1.342, 1.392], p=8.94e-253
- `Family type: couple`: HR 1.376, 95% CI [1.351, 1.403], p=6.91e-243
- `Family type: elderly couple`: HR 1.571, 95% CI [1.545, 1.597], p=0
- `Family type: single parent`: HR 0.623, 95% CI [0.614, 0.632], p=0
- `Profession bucket 1`: HR 0.810, 95% CI [0.796, 0.824], p=5.71e-122
- `Profession bucket 2`: HR 1.044, 95% CI [1.027, 1.062], p=3.23e-07
- `Profession bucket 3`: HR 0.928, 95% CI [0.909, 0.947], p=1.98e-12
- `Profession bucket 4`: HR 0.848, 95% CI [0.828, 0.868], p=9.37e-43
- `Profession bucket 5`: HR 1.250, 95% CI [1.179, 1.325], p=5.07e-14
- `Profession bucket 6`: HR 1.057, 95% CI [1.027, 1.088], p=0.00018
- `Profession bucket 7`: HR 0.868, 95% CI [0.856, 0.881], p=2.3e-84
- `Profession bucket 8`: HR 1.463, 95% CI [1.312, 1.631], p=6.94e-12
- `Profession bucket 9`: HR 0.399, 95% CI [0.363, 0.439], p=6.75e-79
- `Profession bucket unknown`: HR 0.721, 95% CI [0.638, 0.815], p=1.43e-07
