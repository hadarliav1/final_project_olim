# Cox Hazard Model Selection and Results Explanation

Generated: 2026-06-08

Source files used:

- `cox_model_comparison.csv`
- `cox_refined_model_summary.md`
- `cox_refined_model_diagnostics.md`
- `cox_refined_model_results.csv`
- `cox_hazard_main_summary.md`

No models were rerun for this explanation.

## Part 1: Model Selection Explanation

### Why Multiple Cox Specifications Were Tested

The Cox Hazard Model estimates which characteristics are associated with faster or slower departure from Israel over time. A single Cox model can be misleading if the model assumptions are not checked, especially the proportional hazards assumption.

For that reason, the analysis did not stop after the first successful baseline model. Multiple specifications were tested to answer three questions:

1. Are the main findings stable across reasonable model choices?
2. Do the results depend too heavily on one group of variables, such as macroeconomic conditions or service-use variables?
3. Does the preferred model satisfy the assumptions well enough to support thesis-level interpretation?

This is why the baseline Cox model was treated as a starting point, not as the final answer.

### What Each Specification Changed

**Model 1: Baseline Cox**

This was the original full model. It included baseline demographic variables, pre-Aliyah country-context variables, and individual post-Aliyah service-use indicators.

Its advantage is direct interpretation: each hazard ratio can be read as the association between that variable and departure risk, holding the other variables constant.

Its limitation is that it produced 14 proportional hazards diagnostic flags.

**Model 2: Refined Cox With Time Interactions and Strata**

This model kept the same theoretical structure but corrected the main assumption problems.

It stratified by:

- `family_type`
- `profession_bucket`

It added log-time interactions for:

- `age_at_aliyah`
- `gdp_gap_ratio`
- `implied_employability_score`
- `unemployment_pct_at_aliyah`

This allowed selected effects to vary over follow-up time rather than forcing them to remain constant.

**Model 3: Reduced Macro Models**

These models tested whether the main results depended too heavily on inflation and unemployment variables.

Three versions were compared:

- Without inflation
- Without unemployment
- Without both inflation and unemployment

The purpose was sensitivity testing, not automatic variable removal.

**Model 4: Service-Intensity Sensitivity Model**

This model replaced individual service-use indicators with a service-intensity summary. It tested whether service-related findings were robust when services were represented more simply.

The individual service flags and service-intensity summary were not included in the same model, because that would duplicate the same information.

### Why The Baseline Model Was Not Selected

The baseline model had the highest C-index: `0.7175`.

However, it also had 14 proportional hazards diagnostic flags. These included important variables such as:

- `age_at_aliyah`
- `gdp_gap_ratio`
- `implied_employability_score`
- `unemployment_pct_at_aliyah`
- multiple service indicators

This means that for some variables, the association with departure risk did not appear constant over time. A baseline Cox model assumes that hazard ratios are proportional across follow-up time. When that assumption is violated, the hazard ratios may still be useful descriptively, but they are less defensible as final thesis estimates.

Therefore, the baseline model was retained as an important sensitivity benchmark, but it was not selected as the final thesis model.

### Why The Refined Model Was Selected

The refined model was selected because it directly responded to the diagnostic problems found in the baseline model.

It did three important things:

1. It kept the theoretically important variables.
2. It did not remove variables simply because they were difficult.
3. It adjusted the model structure where the proportional hazards assumption was weaker.

The refined model reduced PH diagnostic flags from `14` to `9`. It also eliminated the service-indicator PH flags seen in the baseline diagnostic sample. This makes it more appropriate for assumption-aware thesis interpretation.

### Why A Lower C-Index Does Not Necessarily Mean A Worse Thesis Model

The C-index measures predictive discrimination: how well the model ranks who departs earlier versus later.

That is useful, but it is not the only goal of this thesis model.

The purpose here is not only prediction. The purpose is also interpretation: to understand which pre-Aliyah and post-Aliyah factors are associated with departure risk in a statistically defensible way.

The baseline model had stronger prediction, but weaker assumption diagnostics. The refined model had lower prediction, but better handled the main Cox model assumptions. For a thesis defense, a model that is more assumption-aware can be preferable even if its C-index is lower.

In simple terms:

The baseline model predicts better, but the refined model is more defensible for interpretation.

### Why Proportional Hazards Diagnostics Matter

A Cox model assumes that the relationship between a predictor and departure risk is proportional over time. For example, if a variable is associated with higher departure risk, the model assumes that this relative association is reasonably stable throughout follow-up.

If the proportional hazards assumption is violated, the effect of the variable may change over time. A single hazard ratio may then hide an important time pattern.

That is why the refined model added log-time interactions for selected continuous variables and used stratification for selected categorical variables.

## Part 2: Interpretation of Model Comparison

### Baseline Cox Model

**Purpose**

The baseline model provided the first full estimate using the final hazard-ready dataset and all approved covariates.

**Advantages**

- Highest C-index: `0.7175`
- Direct hazard-ratio interpretation
- Includes individual service indicators
- Useful benchmark for comparison

**Limitations**

- 14 PH diagnostic violations
- Some important variables did not behave as constant hazards over time
- Less defensible as the final inferential model

**Main Takeaway**

The baseline model is a strong benchmark and sensitivity comparison, but not the final thesis model.

### Refined Cox Model

**Purpose**

The refined model tested whether the main conclusions remained when the Cox assumptions were handled more carefully.

**Advantages**

- Directly addresses PH concerns
- Stratifies on `family_type` and `profession_bucket`
- Adds log-time interactions for key continuous variables
- Reduces PH flags from `14` to `9`
- Keeps theoretically important predictors

**Limitations**

- Lower C-index: `0.6329`
- Time-interaction terms are less simple to explain
- Some PH flags remain, especially for age, employability, and unemployment terms

**Main Takeaway**

The refined model is the recommended thesis model because it is more assumption-aware, even though it is not the strongest predictive model.

### Reduced Macro Models

**Purpose**

The reduced macro models tested whether inflation and unemployment were overly driving the findings.

**Advantages**

- Simpler macro specification
- Helps assess robustness of pre-Aliyah country-context findings
- C-index remained reasonably close to the baseline:
  - Without inflation: `0.7127`
  - Without unemployment: `0.7156`
  - Without both: `0.7095`

**Limitations**

- PH violations did not improve
- Model fit became weaker by partial AIC/log-likelihood
- Removing macro variables did not produce a clearer final model

**Main Takeaway**

The reduced macro models support sensitivity analysis, but they do not outperform the refined model as the thesis specification.

### Service-Intensity Sensitivity Model

**Purpose**

The service-intensity model tested whether service findings remained meaningful when service use was summarized rather than represented by individual service flags.

**Advantages**

- Simpler service interpretation
- Same number of PH flags as the refined model: `9`
- C-index remained relatively strong: `0.7134`

**Limitations**

- Loses detail about which specific services are associated with departure risk
- Less useful for thesis interpretation of policy-relevant service categories

**Main Takeaway**

The service-intensity model supports the robustness of service-related findings, but the individual service-flag model is more informative for the thesis.

## Part 3: Robustness of Findings

### GDP Gap Ratio

The GDP gap ratio remained directionally stable and statistically significant in the refined model.

Refined model result:

- HR: `1.329`
- 95% CI: `[1.316, 1.342]`
- p-value: `< 0.001`

The GDP gap also received a time interaction, which was statistically significant. This means the association is not constant across the entire follow-up period. The country-context finding is robust, but the timing of the association should be interpreted carefully.

### Passport Strength

Passport strength remained directionally stable and statistically significant.

Refined model result:

- HR: `1.049`
- 95% CI: `[1.041, 1.057]`
- p-value: `< 0.001`

The passport-strength missingness indicator also remained significant, reflecting historical source coverage patterns rather than individual behavior.

This supports keeping passport strength in the thesis model, with careful wording about missingness.

### Jewish Community Size

Jewish community size remained directionally stable and statistically significant.

Refined model result:

- HR: `1.082`
- 95% CI: `[1.076, 1.088]`
- p-value: `< 0.001`

The PH diagnostic did not flag this variable in the refined model. This makes it one of the cleaner and more stable pre-Aliyah context findings.

### Antisemitism Index

The antisemitism index remained statistically significant in the refined model.

Refined model result:

- HR: `1.020`
- 95% CI: `[1.015, 1.024]`
- p-value: `< 0.001`

However, the refined PH diagnostic did flag it. The direction is meaningful, but the time pattern should be interpreted cautiously.

### Inflation and Unemployment

Inflation and unemployment remained significant in the refined model, and the reduced macro models showed that removing one or both macro variables did not create a better final specification.

Refined model results:

- Inflation at Aliyah: HR `0.768`, p-value `< 0.001`
- Unemployment at Aliyah: HR `0.707`, p-value `< 0.001`
- Unemployment x log(time): HR `1.082`, p-value `< 0.001`

The unemployment interaction means that unemployment's association changes over follow-up time. This is important for interpretation.

### Service-Use Variables

Service-use findings were highly stable directionally.

The diagnostics report shows:

- Service variables directionally stable: `10` of `10`

In the refined model, 9 of 10 individual service indicators had hazard ratios below 1. The strongest lower-risk associations were:

- Voucher request: HR `0.331`
- Employment promotion: HR `0.382`
- Employment center referral: HR `0.482`
- Student Authority: HR `0.530`
- Entrepreneurship request: HR `0.629`
- Non-voucher courses: HR `0.746`
- Income guarantee: HR `0.754`
- Advanced Hebrew: HR `0.793`

Artist aid was not statistically significant in the refined model:

- HR: `1.034`
- p-value: `0.137`

This means the broad service-use finding is robust, but not every service should be interpreted as having the same pattern.

### Overall Robustness Conclusion

The main thesis findings are robust in direction:

- Pre-Aliyah country-context variables remain relevant.
- Service-use indicators remain broadly associated with lower departure risk.
- The refined model changes the interpretation from "one constant effect over time" to "some associations vary over follow-up time."

The results should be presented as associations, not causal effects.
