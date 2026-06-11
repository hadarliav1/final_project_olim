# Missingness Deep-Dive Recommendations

Generated: 2026-06-06T13:48:56

Dataset inspected: `master_analysis_dataset_1990_2022_standardized_normalized.csv`

Features audited:

- `implied_employability_score`
- `passport_strength_score`

No propensity score models or hazard models were run.

## Mechanism Assessment

### Employability score

- Missing count: `406,503`
- Missing percent: `24.96%`
- Departure rate when present: `18.48%`
- Departure rate when missing: `17.30%`
- Difference: `-1.19%`
- Missingness mechanism assessment: **MAR likely; MNAR cannot be ruled out**
- Predictive information in missingness: **Weak/no**
- Rationale: Missingness is patterned by observed variables and/or departure status. It should not be treated as random complete-case loss.

### Passport strength

- Missing count: `179,909`
- Missing percent: `11.05%`
- Departure rate when present: `18.82%`
- Departure rate when missing: `13.09%`
- Difference: `-5.73%`
- Missingness mechanism assessment: **MAR likely; MNAR cannot be ruled out**
- Predictive information in missingness: **Yes**
- Rationale: Missingness is patterned by observed variables and/or departure status. It should not be treated as random complete-case loss.


## MCAR / MAR / MNAR Conclusion

Neither feature should be assumed MCAR.

- `implied_employability_score`: missingness is large and patterned by observed covariates, especially individual/profile availability. This is most consistent with **MAR**, with MNAR not fully testable from observed data.
- `passport_strength_score`: missingness is source-coverage driven and patterned by year/origin. This is also most consistent with **MAR**, with MNAR not fully testable.

MNAR cannot be proven or ruled out from this dataset alone because the unobserved true values for missing cases are unavailable. The safest practical assumption is MAR plus sensitivity checks.

## Does Missingness Contain Predictive Information?

Feature-specific conclusion:

- `passport_strength_score` missingness contains meaningful predictive information, especially through source coverage patterns by Aliyah year/origin and a visible departure-rate difference.
- `implied_employability_score` missingness is strongly patterned by observed covariates, but its direct departure-rate difference is weaker.

Overall, missingness is not just technical noise. Missingness indicators should be retained during modeling or sensitivity checks.

Summary by departure status is written to `missingness_by_departure.csv`.

## Complete-Case Analysis

Not recommended as the primary approach.

Complete-case analysis would remove:

- about one quarter of rows with missing `implied_employability_score`
- over one tenth of rows with missing `passport_strength_score`

This would reduce power and may bias estimates if missingness is related to cohort, origin, or departure.

## Median Imputation

Acceptable as a simple baseline only if paired with missingness indicators.

Median imputation alone is not sufficient because it treats missingness as uninformative.

## Multiple Imputation

Statistically stronger than single imputation if implemented carefully with all modeling covariates, treatment indicators, cohort/year fields, origin context, and outcome/survival information included in the imputation model.

This is especially useful for `implied_employability_score`.

## Missing-Indicator Approach

Recommended as the most practical and robust approach for this thesis stage:

- impute continuous missing values, preferably median or model-based imputation
- add `implied_employability_score_missing_indicator`
- add `passport_strength_score_missing_indicator`
- report sensitivity checks with and without these indicators

## Final Recommendation For Hazard Modeling

Statistically safest: **multiple imputation plus missingness indicators**, followed by a sensitivity model using median imputation plus indicators.

If multiple imputation is too heavy for the thesis workflow, use median imputation plus explicit missingness indicators as the primary practical approach.

Do not use complete-case analysis as the primary hazard model.

## Final Recommendation For Propensity Score Modeling

Statistically safest: **multiple imputation plus missingness indicators** before propensity score estimation.

Practical thesis-ready alternative: median imputation plus missingness indicators. This keeps all immigrants in the propensity score sample and allows missingness itself to help explain treatment/service selection.

Do not use complete-case analysis as the primary propensity score approach.
