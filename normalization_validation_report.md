# Normalization Validation Report

Generated: 2026-06-06T13:03:38

Source table: `normalization_summary.csv`

Figure: `outputs/figures/pre_modeling/normalization_before_after.png`

## Validation Result

- Normalized means approximately zero: `True`
- Normalized standard deviations approximately one: `True`

## Why Normalization Was Performed

Continuous covariates entered the model-ready dataset on very different original scales: years, GDP ratios, passport-strength scores, antisemitism scores, and log community-size measures. Z-score normalization places these features on comparable scales and improves interpretability and numerical stability for downstream propensity score and hazard modeling.

## Why Only Continuous Variables Were Normalized

Z-score normalization is meaningful for continuous variables. It is not appropriate for categorical variables such as gender, family type, and profession group, which require categorical encoding in the modeling step.

## Why Binary Variables Were Left Unchanged

Binary service-use flags already represent interpretable 0/1 treatment exposure. Normalizing them would make coefficients less intuitive and would obscure treatment interpretation.
