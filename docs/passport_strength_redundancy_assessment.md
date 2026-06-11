# Passport Strength Redundancy and Feature-Value Assessment

Status: feature-validity assessment only. No final passport-strength feature table or production visual has been built.

## Bottom Line

Passport strength is theoretically meaningful, but empirically it is highly entangled with economic development. It should not be treated as a fully independent core feature without caution.

Recommendation: **supplement / mobility-context feature**, not a primary standalone explanatory feature at this stage.

Use it if the thesis needs an interpretable mobility-opportunity lens, but avoid presenting it as independent evidence from GDP. In any future regression or predictive stage, passport strength should either be kept out of the same simple model as GDP/GDP-gap, used in a separate sensitivity specification, or explicitly evaluated with multicollinearity diagnostics.

## Step 1: Conceptual Differentiation

### Raw GDP

Raw origin GDP captures the broad economic development level of the immigrant's origin country before Aliyah. It proxies national income, institutional capacity, labor-market development, educational infrastructure, and general economic opportunity. It does not directly measure whether a person can easily move elsewhere.

### GDP-Gap

GDP-gap captures the origin economy relative to Israel. It is more behaviorally interpretable than raw GDP because it asks whether Israel represented an economic upgrade, peer destination, or downgrade relative to the origin context. It can capture opportunity distance, economic similarity, and the plausibility of return or onward movement.

### Passport Strength

Passport strength captures a different theoretical construct: **legal and practical mobility opportunity**. It measures how many destinations a passport can access without prior visa barriers. It may proxy:

- ease of relocation or re-emigration
- access to alternative destinations
- global integration
- diplomatic ties and international recognition
- feasibility of testing options abroad
- ability to leave Israel without high visa friction

Conceptually, this is not identical to GDP. A country can be wealthy but diplomatically constrained, or moderately wealthy but have strong mobility access through regional blocs or international agreements.

Empirically, however, passport strength is also a strong development proxy. Wealthy, politically stable, globally integrated countries tend to have stronger passports. Therefore the feature is best understood as **mobility opportunity layered on top of development**, not as a cleanly independent dimension.

## Step 2: Empirical Redundancy Test

This assessment used the preliminary source-backed passport join:

- DEMIG modern ISO3 aggregate for 1990-2005.
- Henley local CSV for 2006-2022.
- Existing GDP and repaired GDP-gap features.

Important data-quality note: the local Henley CSV contains implausible `visa_free_count = 0` values for many countries, especially 2007 and 2009. Examples include the United States, France, Canada, Australia, and the United Kingdom. These are not credible passport scores and should be treated as structural missingness or repaired from source before production use.

After treating Henley zero scores as missing, the matched passport-GDP analysis cohort contains `1,000,502` rows.

### Correlation With GDP Features

| Comparison | N | Pearson | Spearman | Assessment |
|---|---:|---:|---:|---|
| Passport strength vs raw GDP | 1,000,502 | 0.8598 | 0.8261 | Very high redundancy risk |
| Passport strength vs GDP-gap ratio | 1,000,502 | 0.7434 | 0.7460 | High redundancy risk |
| Passport strength vs GDP-gap absolute | 1,000,502 | -0.6884 | -0.6243 | Moderate-high inverse relationship |

Log raw GDP alone explains about `52.8%` of passport-strength variation in this preliminary matched cohort. That is not total redundancy, but it is strong enough to create serious interpretability and modeling concerns.

### Divergence Cases

Divergence cases are useful because they show whether passport strength can say anything beyond GDP.

Examples of lower-GDP but relatively stronger mobility than GDP predicts:

- Moldova in later years: moderate GDP, comparatively strong passport scores.
- Brazil, Argentina, Chile, Mexico in later years: medium GDP but high passport mobility.
- Ethiopia appears as "stronger than GDP predicts" statistically because GDP is extremely low; however, its absolute passport score remains low, and departure rates remain very low. This is a warning that residual interpretation must be careful.

Examples of high-GDP but relatively weaker mobility than GDP predicts after removing invalid Henley zeros:

- Germany 1993 in the preliminary DEMIG aggregate.
- Switzerland 1993.

These divergence cases suggest the construct is not perfectly identical to GDP. Still, most large cohort patterns track GDP closely.

## Step 3: Outcome Association Comparison

Passport strength is associated with departure, but the pattern resembles GDP-based patterns.

Passport-strength quartiles after excluding invalid Henley zeros:

| Passport band | Rows | Median passport score | Median raw GDP | Departure rate |
|---|---:|---:|---:|---:|
| Low passport | 279,272 | 22 | $10.0k | 10.7% |
| Medium-low | 221,128 | 32 | $12.1k | 17.7% |
| Medium-high | 255,853 | 98 | $35.5k | 29.6% |
| High passport | 244,249 | 159 | $48.1k | 26.0% |

GDP quartiles:

| GDP band | Rows | Median passport score | Median raw GDP | Departure rate |
|---|---:|---:|---:|---:|
| Low GDP | 250,932 | 25 | $5.5k | 9.2% |
| Medium-low GDP | 254,839 | 33 | $15.9k | 18.2% |
| Medium-high GDP | 284,116 | 95 | $28.8k | 32.5% |
| High GDP | 210,615 | 167 | $50.4k | 22.0% |

This shows passport strength tracks the same broad gradient as GDP. The strongest evidence for incremental value is in mixed cases:

| GDP high? | Passport high? | Rows | Departure rate | Interpretation |
|---|---:|---:|---:|---|
| Low GDP | Low passport | 409,415 | 12.3% | Low development and low mobility: lowest departure |
| Low GDP | High passport | 90,353 | 19.9% | Mobility may add departure opportunity beyond GDP |
| High GDP | Low passport | 89,540 | 20.6% | GDP without mobility still associated with departure |
| High GDP | High passport | 411,194 | 29.6% | Highest combined opportunity context |

The 2x2 comparison is the strongest evidence that passport strength may add some behavioral information: among lower-GDP rows, higher passport strength is associated with a higher departure rate (`19.9%` vs `12.3%`). However, this is still descriptive and may reflect region, cohort, EU status, networks, or unobserved country characteristics.

## Step 4: Multicollinearity Risk

Risk level: **high**.

Reasons:

- Pearson correlation with raw GDP is about `0.86` after removing invalid Henley zero scores.
- Spearman correlation with raw GDP is about `0.83`, indicating very similar country ranking.
- GDP-gap correlations are also high.
- Passport strength may absorb the same broad development/integration signal as GDP.

Modeling implication:

- Do not include passport strength naively alongside raw GDP and GDP-gap in a simple regression and interpret all coefficients independently.
- If used in modeling, treat it as a separate specification, a robustness check, or a mobility-context control.
- If included with GDP, report multicollinearity diagnostics such as VIF and consider centering/residualizing only if the thesis explicitly explains what the residualized feature means.

Interpretability tradeoff:

- Passport strength is easy to explain to lecturers and has a clear mobility mechanism.
- But because it strongly overlaps with GDP, it can make the feature set feel repetitive unless positioned carefully.

## Step 5: Thesis Positioning Recommendation

Recommended status: **B/C: Supplementary interpretive feature / mobility-context feature only**.

Do not make passport strength a core feature equal in status to GDP or GDP-gap unless the final historical reconstruction shows stronger independent patterns than this preliminary check.

Best thesis use:

- Present passport strength as a mobility-opportunity lens.
- Use it to support the argument that departure may be easier for immigrants whose origin-country context provides more global access.
- Explicitly state that it overlaps with GDP and international development.
- Use it after GDP/GDP-gap, not instead of them.

Do not overclaim:

- Do not say strong passports cause departure.
- Do not say it is independent of GDP.
- Do not imply that each immigrant personally retained or used the origin passport after Aliyah.

## Step 6: Visualization Strategy

Only if the feature is retained after production reconstruction, use **one simple complementary chart**:

**Recommended chart:** departure rate by passport-strength level.

Design:

- X-axis: Low / Medium / High passport strength using human-readable score bands.
- Y-axis: departure rate.
- Subtitle: "Passport strength measured in the Aliyah year using source-backed visa-free destination counts."
- Include an overall departure-rate reference line.
- Add one caveat: "Association only; not causal inference."

Why this chart:

- It answers the research question directly.
- It is intuitive for MBA/thesis audiences.
- It complements GDP by focusing on mobility opportunity rather than income.

Avoid:

- scatterplots against GDP as the main presentation visual
- regression coefficient charts
- dashboards or multi-panel diagnostics
- a chart that repeats the GDP story without a mobility interpretation

## Final Recommendation

**Keep as supplementary / mobility-context feature, not as a core standalone feature.**

Passport strength is theoretically valuable because it captures legal global mobility and alternative migration options. But empirically it is highly correlated with GDP and GDP-gap. It should be included only if:

1. the final feature repairs historical-country coverage using direct DEMIG historical entities,
2. invalid Henley zero scores are handled transparently,
3. validation reports show acceptable coverage,
4. the thesis positions the feature as mobility context rather than an independent economic driver.

If the final production feature still shows near-perfect redundancy with GDP, exclude it from regression-style analysis and keep it, at most, as a short interpretive robustness/supplement.
