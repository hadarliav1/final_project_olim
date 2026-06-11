# Antisemitism Environment Feature Section

## Validation

| metric | value |
| --- | --- |
| total_rows | 1628784.000 |
| covered_rows | 1625120.000 |
| missing_rows | 3664.000 |
| direct_source_rows | 939311.000 |
| approximated_rows | 685809.000 |
| coverage_percentage | 99.775 |
| duplicate_immigrant_ids | 0.000 |
| invalid_score_rows | 0.000 |

Validation passed: no duplicate immigrant IDs and no antisemitism scores outside the valid 0-100 range.

## Group Summary

| antisemitism_group | rows | leavers | median_score | min_score | max_score | median_gdp | median_gdp_gap_ratio | departure_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Low antisemitism | 144461 | 40152 | 9.000 | 3.000 | 19.000 | 54823.488 | 1.554 | 0.278 |
| Medium antisemitism | 1066708 | 187419 | 33.774 | 20.000 | 34.000 | 11183.667 | 0.548 | 0.176 |
| High antisemitism | 413951 | 68454 | 38.000 | 35.000 | 93.000 | 14074.878 | 0.393 | 0.165 |

## Correlation With GDP Features

| comparison | rows | pearson | spearman |
| --- | --- | --- | --- |
| Antisemitism vs GDP per capita PPP | 1604394 | -0.498 | -0.301 |
| Antisemitism vs GDP-gap ratio | 1604394 | -0.507 | -0.428 |
| Antisemitism vs GDP-gap absolute | 1604394 | 0.486 | 0.386 |

## Interpretation

This feature is descriptive and contextual. It should not be interpreted as evidence that antisemitism causes departure behavior.

Measured results:

- Coverage is 99.78%.
- Lower-antisemitism origins have the highest departure rate: 27.8%.
- Higher-antisemitism origins have a lower departure rate: 16.5%.
- Antisemitism score is negatively correlated with GDP: Pearson -0.498, Spearman -0.301.
- Antisemitism score is negatively correlated with GDP-gap ratio: Pearson -0.507, Spearman -0.428.
- Median GDP is much higher in low-antisemitism origins ($54.8k) than in high-antisemitism origins ($14.1k).

Assessment:

The antisemitism feature appears strongly confounded with country-development differences. It captures a broader origin-country social and development context rather than a clean independent antisemitism exposure. It may add some non-economic contextual meaning, but the measured outcome pattern is largely aligned with wealthier, more globally mobile origin countries showing higher departure rates.

## Final Conclusion

Recommendation: **B. Supplementary contextual feature.**

Rationale:

- Not core: the outcome pattern is heavily confounded by GDP and GDP-gap.
- Not removed: the feature has excellent coverage and captures a social/political origin-country dimension not directly represented by GDP.
- Best use: contextual interpretation only, with explicit caution that it is descriptive and not causal.

Figures:

- `outputs/figures/pre_aliyah_antisemitism/antisemitism_departure_rates_final.png`
- `outputs/figures/pre_aliyah_antisemitism/antisemitism_gdp_overlap_final.png`
