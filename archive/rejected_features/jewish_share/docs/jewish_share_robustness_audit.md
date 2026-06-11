# Jewish Share Robustness Audit

## Grouping Robustness

Population-balanced quintile departure rates:

| jewish_share_quintile | sample_size | departure_rate_pct | median_jewish_share | median_gdp | median_gdp_gap_ratio | median_antisemitism_score |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 | 324,653 | 20.7446 | 0.0009 | 14926.2447 | 0.3938 | 30.0000 |
| Q2 | 324,652 | 24.3430 | 0.0032 | 18013.6445 | 0.5967 | 30.0000 |
| Q3 | 324,652 | 13.0115 | 0.0040 | 11183.6667 | 0.5484 | 33.7738 |
| Q4 | 324,652 | 13.8068 | 0.0040 | 10118.2671 | 0.4312 | 33.7738 |
| Q5 | 324,652 | 18.7881 | 0.0094 | 44259.9005 | 1.2384 | 37.0000 |

Population-balanced decile departure rates:

| jewish_share_decile | sample_size | departure_rate_pct | median_jewish_share | median_gdp | median_gdp_gap_ratio | median_antisemitism_score |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | 162,327 | 13.1512 | 0.0000 | 2322.9226 | 0.0531 | 23.0000 |
| D2 | 162,326 | 28.3380 | 0.0011 | 27047.1654 | 0.7903 | 30.0000 |
| D3 | 162,326 | 25.2714 | 0.0032 | 18452.6087 | 0.6116 | 30.0000 |
| D4 | 162,326 | 23.4146 | 0.0040 | 11214.3333 | 0.5557 | 33.7738 |
| D5 | 162,326 | 13.0755 | 0.0040 | 11214.3333 | 0.5557 | 33.7738 |
| D6 | 162,326 | 12.9474 | 0.0040 | 11183.6667 | 0.5484 | 33.7738 |
| D7 | 162,326 | 11.8077 | 0.0040 | 9188.5106 | 0.4312 | 33.7738 |
| D8 | 162,326 | 15.8058 | 0.0072 | 11121.0117 | 0.3781 | 38.0000 |
| D9 | 162,326 | 16.0991 | 0.0072 | 16382.0524 | 0.4121 | 38.0000 |
| D10 | 162,326 | 21.4772 | 0.0173 | 51773.6140 | 1.5469 | 9.0000 |

The original threshold pattern is **not monotonic** and is sensitive to country composition. Quintiles produce departure rates [20.74, 24.34, 13.01, 13.81, 18.79]; deciles produce [13.15, 28.34, 25.27, 23.41, 13.08, 12.95, 11.81, 15.81, 16.1, 21.48]. This indicates that the apparent Jewish-share relationship is not a smooth dose-response pattern.

## Composition: Very Low vs Low

Top drivers of the **Very Low** group:

| origin_country_en | immigrant_count | departure_rate_pct |
| --- | --- | --- |
| Ethiopia | 82,322 | 0.8880 |
| India | 6,681 | 6.4811 |
| פרו | 2,793 | 16.6846 |
| מרוקו | 2,685 | 14.3389 |
| קולומביה | 2,576 | 23.0978 |

Top drivers of the **Low** group:

| origin_country_en | immigrant_count | departure_rate_pct |
| --- | --- | --- |
| Brazil | 10,414 | 28.2888 |
| South Africa | 9,271 | 21.5403 |
| Romania | 6,233 | 28.9106 |
| Iran | 5,356 | 9.4473 |
| Bulgaria | 4,736 | 47.2551 |

The Very Low group has a low departure rate primarily because it is dominated by Ethiopia and India-style low-GDP / distinct migration-context origins with very low departure rates. The Low group is much higher because it contains a different mix, including Brazil, South Africa, Romania, Bulgaria, Turkey, Mexico, Italy, Yugoslavia, Spain, and Poland-type contexts with substantially higher departure rates. The jump from 4.2% to 27.0% is therefore mostly a composition shift, not evidence that a slightly higher Jewish share mechanically increases departure.

## Feature Validity

Correlations:

| comparison_feature | n | pearson | spearman | partial_corr_controlling_log_gdp |
| --- | --- | --- | --- | --- |
| Jewish Community Size log | 1,623,261 | 0.1245 | 0.4247 |  |
| GDP per capita PPP | 1,603,627 | 0.0994 | 0.1696 |  |
| GDP-gap ratio | 1,603,627 | 0.1140 | 0.1660 |  |
| GDP-gap absolute | 1,603,627 | -0.1066 | -0.2546 |  |
| Departure outcome | partial controlling log GDP | 1,603,627 | -0.0145 | -0.0458 | -0.0329 |
| Jewish Community Size log | partial controlling log GDP | 1,603,627 | 0.1236 | 0.4085 | 0.0834 |
| GDP-gap ratio | partial controlling log GDP | 1,603,627 | 0.1140 | 0.1660 | 0.0614 |

Jewish share is only weakly correlated with GDP per capita (Pearson 0.099, Spearman 0.170) and moderately related to Jewish Community Size (Pearson 0.124, Spearman 0.425). After controlling for log GDP, the partial correlation between Jewish share and departure is -0.033; the partial correlation with Jewish Community Size is 0.083.

## Final Answer

The apparent relationship is best described as:

**Mostly explained by a few origin-country compositions, and not robust as a smooth independent relationship.**

It is not simply GDP composition, because Jewish share has weak direct correlation with GDP and the GDP-controlled association with departure remains nonzero. However, the balanced quintile/decile results and country scatter show that the pattern is driven by which countries fall into each Jewish-share band. This feature is useful as descriptive context, but it should not be presented as a core explanatory feature unless modeled with country/region controls and sensitivity checks.
