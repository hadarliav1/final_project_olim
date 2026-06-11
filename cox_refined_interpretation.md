# Cox Refined Model Interpretation

Generated: 2026-06-07T21:45:53

## What Changed From The Baseline Model

The baseline Cox model was not treated as final. The refined analysis compared the original model with a time-interaction and stratified model, reduced macro-variable models, and a service-intensity sensitivity model.

The recommended model stratifies by `family_type` and `profession_bucket` and adds log-time interactions for `age_at_aliyah`, `gdp_gap_ratio`, `implied_employability_score`, and `unemployment_pct_at_aliyah`.

This refinement improves assumption-awareness but does not improve predictive discrimination. The baseline model has the higher C-index, while the refined model is more defensible for thesis interpretation because it responds directly to the PH diagnostics.

## Findings That Remained Stable

Most individual service-use indicators remain associated with lower departure risk. In the refined model, `9` of `10` individual service indicators have hazard ratios below 1.

Country-context features remain relevant. Statistically significant pre-Aliyah/context terms in the refined model include: GDP gap ratio, Jewish community size, Passport strength, Passport missing, Antisemitism index, Inflation at Aliyah, Unemployment at Aliyah, GDP gap x log(time), Unemployment x log(time).

## Findings That Weakened Or Require More Care

Variables with log-time interactions should be interpreted as time-dependent associations, not as a single constant hazard ratio across all follow-up years. The refined model improves the representation of non-proportionality, but it also makes those variables less simple to present.

## Service-Use Interpretation

Service-use indicators remain associated with lower departure risk overall, especially voucher request, employment promotion, employment center referral, Student Authority, income guarantee, entrepreneurship, advanced Hebrew, and non-voucher courses. This is an association and may reflect eligibility, selection into support services, or unobserved need.

## Pre-Aliyah Context Interpretation

GDP gap ratio, Jewish community size, passport strength, antisemitism, inflation, and unemployment retain meaningful associations with departure risk. These should be interpreted as country-context associations, not causal effects.

## Recommended Thesis Wording

Use: “associated with higher/lower departure risk.”

Do not use: “caused departure,” “prevented departure,” or “reduced departure because of service use.”

## Presentation Recommendation

Show the refined forest plot, the model comparison table, and one slide explaining the tradeoff: the baseline model has stronger discrimination, while the refined model is more assumption-aware. The presentation should emphasize stable directions across models rather than claiming that the refined model is uniformly superior.
