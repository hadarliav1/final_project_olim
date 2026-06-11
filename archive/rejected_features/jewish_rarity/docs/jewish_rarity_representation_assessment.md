# Jewish Rarity Representation Assessment

## Purpose

This audit reframes the feature around the original theoretical construct: **how rare it was to be Jewish in the immigrant's origin environment**, rather than the absolute size of the Jewish community.

## Representations Tested

| label | coverage_pct | pearson_with_departure | spearman_with_departure | partial_corr_departure_control_log_gdp | partial_corr_departure_control_all_features | quintile_rates | decile_abs_rank_trend | decile_range_pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jewish share | 99.661 | -0.015 | -0.044 | -0.033 | -0.057 | 20.74; 24.34; 13.01; 13.81; 18.79 | 0.261 | 16.530 |
| Non-Jewish probability | 99.661 | 0.015 | 0.044 | 0.033 | 0.057 | 17.46; 16.28; 12.60; 22.07; 22.28 | 0.200 | 19.459 |
| Jews per 10,000 residents | 99.661 | -0.015 | -0.044 | -0.033 | -0.057 | 20.74; 24.34; 13.01; 13.81; 18.79 | 0.261 | 16.530 |
| Residents per Jew | 99.657 | -0.104 | 0.044 | 0.032 | 0.007 | 17.46; 16.29; 12.60; 22.07; 22.28 | 0.200 | 19.471 |
| Log residents per Jew | 99.657 | -0.061 | 0.044 | 0.083 | 0.047 | 17.46; 16.29; 12.60; 22.07; 22.28 | 0.200 | 19.471 |
| -log10 Jewish share | 99.657 | -0.061 | 0.044 | 0.083 | 0.047 | 17.46; 16.29; 12.60; 22.07; 22.28 | 0.200 | 19.471 |

## Interpretation

All tested representations have the same source coverage because they are transformations of the same Jewish-population/share layer. Coverage is about 99.66%.

The most intuitive rarity representation is **log residents per Jew**. Its correlations with departure are weak:

- Pearson: -0.061
- Spearman: 0.044
- Partial correlation controlling for log GDP: 0.083
- Partial correlation controlling for GDP, GDP-gap, passport strength, antisemitism, and Jewish community size: 0.047

Its quintile rates are: 17.46; 16.29; 12.60; 22.07; 22.28.

The mathematically strongest ranked representation is **Jewish share**, but it still does not produce a stable, interpretable dose-response relationship. Decile patterns remain irregular and are driven by country composition rather than a smooth rarity gradient.

## Conclusion

No tested representation produces a robust, stable, and interpretable relationship strong enough for a core thesis feature.

**Recommendation: remove Jewish rarity / Non-Jewish Probability from the core thesis.**

It can be mentioned as a rejected or appendix-level construct: theoretically meaningful, but empirically unstable after testing alternative formulations and controlling for GDP and existing contextual features.
