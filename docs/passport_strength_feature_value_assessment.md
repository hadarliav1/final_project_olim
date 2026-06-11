# Passport Strength Feature-Value Assessment

## Decision

**KEEP AS SUPPLEMENTARY FEATURE.**

Passport Strength is interpretable and behaviorally relevant, but not strong enough to be a core thesis feature. It remains highly redundant with GDP/GDP-gap and still has systematic historical missingness after source-backed reconstruction.

## Part 1: Impact of Missing Rows

| cohort | rows | leavers | departure_rate | median_gdp | mean_gdp | median_gdp_gap_ratio | median_gdp_gap_absolute | min_year | max_year |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| missing_after_reconstruction | 179996 | 23579 | 0.131 | 9188.511 | 9493.906 | 0.431 | 12121.328 | 1990 | 2022 |
| covered_after_reconstruction | 1448788 | 272668 | 0.188 | 12271.685 | 20872.240 | 0.556 | 9208.333 | 1990 | 2022 |

Remaining missing rows have a departure rate of 13.10%, compared with 18.82% among covered rows. Missingness is systematic: it is concentrated in USSR-labeled 1993-1995 rows and smaller uncovered country-year pockets. Complete coverage could change exact estimates, especially for historical cohorts, but it is unlikely to reverse the broad finding that high-passport groups show higher departure rates among the covered/reconstructed population.

### Top Remaining Missing Origin Countries

| origin_country | rows | departure_rate | median_gdp | median_gdp_gap_ratio | min_year | max_year |
| --- | --- | --- | --- | --- | --- | --- |
| בריה"מ | 170548 | 0.122 | 9188.511 | 0.431 | 1993 | 2022 |
| רומניה | 5771 | 0.283 | 14771.567 | 0.502 | 1990 | 2009 |
| ונצואלה | 903 | 0.134 |  |  | 2014 | 2022 |
| יוגוסלביה | 885 | 0.524 | 6642.466 | 0.312 | 1994 | 2021 |
| גרמניה | 316 | 0.345 | 43206.398 | 1.693 | 1990 | 1992 |
| קובה | 296 | 0.314 |  |  | 2014 | 2022 |
| רוסיה | 171 | 0.158 | 29643.596 | 1.170 | 1990 | 1992 |
| צ'כוסלובקיה | 144 | 0.542 | 12473.070 | 0.559 | 1994 | 2009 |
| אזרביג'אן | 136 | 0.103 | 10776.068 | 0.425 | 1990 | 1992 |
| תימן | 116 | 0.095 |  |  | 1990 | 2021 |
| אוזבקיסטאן | 89 | 0.067 |  |  | 1990 | 1990 |
| שאר אסיה | 64 | 0.312 |  |  | 1990 | 1999 |
| שאר אפריקה | 58 | 0.259 |  |  | 1990 | 2020 |
| קונגו | 47 | 0.170 |  |  | 1992 | 2018 |
| שאר אמריקה הדרומית | 40 | 0.400 |  |  | 1990 | 2020 |
| גואדאלופ | 34 | 0.059 |  |  | 2014 | 2022 |
| גיברלטר | 32 | 0.156 |  |  | 2014 | 2022 |
| אוקראינה | 29 | 0.207 |  |  | 1990 | 1990 |
| גרמניה המערבית | 28 | 0.464 |  |  | 1996 | 2002 |
| אפריקה ב.צ.נ. | 28 | 0.321 |  |  | 1990 | 2022 |

### Top Remaining Missing Aliyah Years

| aliyah_year | rows | departure_rate | median_gdp | median_gdp_gap_ratio |
| --- | --- | --- | --- | --- |
| 1994 | 67454 | 0.123 | 9188.511 | 0.431 |
| 1993 | 65545 | 0.121 | 10118.267 | 0.480 |
| 1995 | 38401 | 0.128 | 8114.557 | 0.374 |
| 1990 | 1890 | 0.232 |  |  |
| 1996 | 883 | 0.310 | 7417.951 | 0.332 |
| 1991 | 783 | 0.258 | 16316.912 | 0.644 |
| 1992 | 732 | 0.247 | 15324.971 | 0.601 |
| 1997 | 595 | 0.318 | 14771.567 | 0.502 |
| 1999 | 544 | 0.458 | 14926.245 | 0.485 |
| 2000 | 384 | 0.435 | 14589.407 | 0.469 |
| 1998 | 313 | 0.294 | 15043.976 | 0.498 |
| 2001 | 270 | 0.363 | 14613.944 | 0.457 |
| 2014 | 210 | 0.338 | 17899.970 | 0.602 |
| 2015 | 200 | 0.235 | 18196.793 | 0.601 |
| 2018 | 193 | 0.155 | 15545.667 | 0.489 |
| 2017 | 182 | 0.143 | 15045.122 | 0.481 |
| 2019 | 160 | 0.231 | 18420.987 | 0.566 |
| 2022 | 155 | 0.116 | 19363.924 | 0.571 |
| 2002 | 143 | 0.287 | 15060.049 | 0.464 |
| 2016 | 141 | 0.135 | 18175.393 | 0.591 |

## Part 2: Incremental Information Test

| comparison | rows | pearson | spearman | r_squared_linear | r_squared_log_x |
| --- | --- | --- | --- | --- | --- |
| Passport Strength vs GDP per capita PPP | 1431241 | 0.867 | 0.699 | 0.751 | 0.491 |
| Passport Strength vs GDP-gap ratio | 1431241 | 0.702 | 0.486 | 0.492 | 0.267 |
| Passport Strength vs GDP-gap absolute | 1431241 | -0.570 | -0.277 | 0.325 |  |

GDP alone explains about 49.1% of Passport Strength variation using log GDP. This is substantial but not complete. Passport Strength is therefore not independent from economic development, but it is not perfectly reducible to GDP either.

## Part 3: Within-GDP Analysis

| gdp_group | passport_level | rows | leavers | median_passport_strength | median_gdp | median_gdp_gap_ratio | departure_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Low GDP | Weak passports | 506715 | 55737 | 12.000 | 10482.631 | 0.339 | 0.110 |
| Low GDP | Medium passports | 10728 | 1641 | 56.000 | 7793.213 | 0.186 | 0.153 |
| Low GDP | Strong passports | 197 | 33 | 116.000 | 9801.029 | 0.235 | 0.168 |
| Medium GDP | Weak passports | 341362 | 54980 | 7.000 | 11214.333 | 0.556 | 0.161 |
| Medium GDP | Medium passports | 53765 | 11356 | 79.000 | 16896.183 | 0.438 | 0.211 |
| Medium GDP | Strong passports | 44282 | 8887 | 136.000 | 17236.026 | 0.393 | 0.201 |
| High GDP | Weak passports | 55474 | 12477 | 28.000 | 21214.777 | 0.699 | 0.225 |
| High GDP | Medium passports | 77517 | 21754 | 85.000 | 30103.233 | 0.863 | 0.281 |
| High GDP | Strong passports | 341201 | 101918 | 119.000 | 46702.905 | 1.249 | 0.299 |

### Effect Sizes Within GDP Groups

| gdp_group | weak_departure_rate | strong_departure_rate | strong_minus_weak_pp | strong_divided_by_weak |
| --- | --- | --- | --- | --- |
| Low GDP | 0.110 | 0.168 | 5.752 | 1.523 |
| Medium GDP | 0.161 | 0.201 | 3.963 | 1.246 |
| High GDP | 0.225 | 0.299 | 7.379 | 1.328 |

Within similar GDP environments, Passport Strength still distinguishes departure behavior, but the evidence is uneven. The weak-to-strong gap remains positive in all three GDP groups, while the medium-GDP group is not strictly monotonic because medium-passport rows are slightly above strong-passport rows. The low-GDP strong-passport cell is also small, so it should be interpreted cautiously.

## Part 4: Robustness: Current vs Reconstructed Sample

| passport_level | rows | leavers | median_passport_strength | median_gdp | median_gdp_gap_ratio | departure_rate | sample | strong_minus_weak_pp_sample | strong_divided_by_weak_sample |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Weak passports | 491870 | 67589 | 27.000 | 10482.631 | 0.339 | 0.137 | current_covered_sample | 15.171 | 2.104 |
| Medium passports | 138314 | 33594 | 80.000 | 20403.455 | 0.608 | 0.243 | current_covered_sample | 15.171 | 2.104 |
| Strong passports | 370318 | 107068 | 126.000 | 41146.130 | 1.183 | 0.289 | current_covered_sample | 15.171 | 2.104 |
| Weak passports | 912750 | 124859 | 13.000 | 11183.667 | 0.548 | 0.137 | reconstructed_sample | 15.068 | 2.102 |
| Medium passports | 149607 | 36720 | 80.000 | 20097.835 | 0.607 | 0.245 | reconstructed_sample | 15.068 | 2.102 |
| Strong passports | 386431 | 111089 | 119.000 | 43184.750 | 1.203 | 0.287 | reconstructed_sample | 15.068 | 2.102 |

The group ordering is stable after reconstruction: strong passports remain highest and weak passports remain lowest. The effect size shrinks after reconstruction because recovered historical rows are disproportionately low-mobility and lower-departure.

## Part 5: Feature Value Scorecard

| feature | coverage_score | historical_validity_score | interpretability_score | novelty_beyond_gdp_score | departure_behavior_relevance_score | data_quality_score | coverage_rate | average_score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GDP | 10 | 8 | 9 | 10 | 8 | 8 | 0.987 | 8.833 |
| GDP-gap | 10 | 9 | 9 | 8 | 9 | 9 | 0.987 | 9.000 |
| Antisemitism Environment Index | 9 | 5 | 7 | 7 | 6 | 6 | 0.998 | 6.667 |
| Passport Strength | 7 | 6 | 9 | 4 | 7 | 5 | 0.889 | 6.333 |

## Final Recommendation

**KEEP AS SUPPLEMENTARY FEATURE.**

Quantitative justification:

- Coverage after source-backed reconstruction is high enough for supplementary use but not full-population clean: about 88.95%, with roughly 180k systematic missing rows from historical country-years.
- Passport Strength is strongly correlated with GDP and GDP-gap, creating redundancy and multicollinearity risk.
- Log GDP explains a large share of Passport Strength variation, but not all of it.
- Within-GDP comparisons show some remaining mobility signal, especially outside the high-GDP group.
- The current-to-reconstructed robustness check preserves the broad ordering of weak < medium < strong passport departure rates.

Use in thesis:

- Keep as a mobility-opportunity context feature.
- Do not present as an independent core feature equal to GDP or GDP-gap.
- Do not include naively alongside GDP/GDP-gap in coefficient-style interpretation without multicollinearity diagnostics.
- If space is limited, place it in a supplementary/appendix section rather than the main result sequence.
