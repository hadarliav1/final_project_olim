# Antisemitism Environment Index Summary

## Source Evaluation

Primary source used: ADL Global 100 2014. The source measures antisemitic attitudes, not antisemitic incidents. Its score is the percentage of adults in a country or territory who answered at least 6 of 11 antisemitic stereotype statements as probably true. Fieldwork was conducted from July 2013 to February 2014.

Other sources were evaluated but not used as the primary production source:

- FRA surveys: strong for Jewish experiences and perceived insecurity, but limited mainly to EU countries and not suitable for global origin-country coverage.
- Pew and World Values Survey: academically credible and sometimes historical, but country coverage and Jewish-specific question availability are uneven.
- Hate-crime and incident datasets: behaviorally relevant, but reporting systems differ sharply across countries, creating severe comparability bias.
- ADL A.T.L.A.S. and current ADL Global 100 dashboards: conceptually relevant, but current country tables are distributed through interactive/request-data flows rather than a simple reproducible CSV in this project.

## Feature Definition

The feature captures origin-country antisemitic-attitude environment: broad social acceptance of negative Jewish stereotypes. It does not directly measure physical danger, state policy, Jewish community experience, or individual immigrant exposure.

## Historical Feasibility

Historical entities are not silently mapped to a single successor country. They are flagged:

- USSR: cohort-weighted successor-state approximation using ADL-covered post-Soviet successor states observed in the immigrant data.
- Yugoslavia: cohort-weighted successor-state approximation using ADL-covered successor states.
- Czechoslovakia: successor approximation based on available Czech score; Slovakia is not directly covered in the ADL table.
- East/West Germany: unified Germany proxy.

These are contextual approximations, not reconstructed historical survey observations.

## Coverage Audit

- Total immigrant rows: 1,628,784
- Covered rows: 1,625,120 (99.78%)
- Direct ADL country-score rows: 939,311 (57.67%)
- Approximated rows: 685,809 (42.11%)
- Remaining missing rows: 3,664 (0.22%)
- Overall departure rate in full population: 18.19%
- Departure rate among covered rows: 18.22%

### Coverage by Method

| reconstruction_method | missing_flag | approximation_flag | rows | leavers | share_of_all_rows | departure_rate |
| --- | --- | --- | --- | --- | --- | --- |
| direct_country_score | False | False | 939311 | 216733 | 0.577 | 0.231 |
| ussr_successor_weighted | False | True | 562002 | 72690 | 0.345 | 0.129 |
| adl_published_regional_average_sub_saharan_africa | False | True | 82466 | 777 | 0.051 | 0.009 |
| adl_published_regional_average_eastern_europe | False | True | 34454 | 3214 | 0.021 | 0.093 |
|  | True | False | 3664 | 222 | 0.002 | 0.061 |
| adl_published_regional_average_americas | False | True | 2234 | 1009 | 0.001 | 0.452 |
| yugoslavia_successor_weighted | False | True | 1954 | 936 | 0.001 | 0.479 |
| adl_published_regional_average_mena | False | True | 1659 | 280 | 0.001 | 0.169 |
| adl_published_regional_average_western_europe | False | True | 389 | 157 | 0.000 | 0.404 |
| czechoslovakia_successor_weighted | False | True | 272 | 132 | 0.000 | 0.485 |
| adl_published_regional_average_asia | False | True | 262 | 74 | 0.000 | 0.282 |
| adl_published_regional_average_oceania | False | True | 45 | 6 | 0.000 | 0.133 |
| germany_unified_proxy | False | True | 32 | 13 | 0.000 | 0.406 |
| west_bank_gaza_proxy | False | True | 19 | 0 | 0.000 | 0.000 |
| south_korea_proxy_for_unspecified_korea | False | True | 15 | 4 | 0.000 | 0.267 |
| vietnam_unified_proxy | False | True | 6 | 0 | 0.000 | 0.000 |

### Remaining Missing Origins

| origin_country | origin_country_iso3 | reconstruction_method | rows | leavers | antisemitism_score | missing_rows | departure_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ישראל | ISR |  | 3366 | 136 |  | 3366 | 0.040 |
| שאר אסיה |  |  | 64 | 20 |  | 64 | 0.312 |
| שאר אפריקה |  |  | 58 | 15 |  | 58 | 0.259 |
| קונגו |  |  | 47 | 8 |  | 47 | 0.170 |
| שאר אמריקה הדרומית |  |  | 40 | 16 |  | 40 | 0.400 |
| אפריקה ב.צ.נ. |  |  | 28 | 9 |  | 28 | 0.321 |
| שאר אמריקה המרכזית |  |  | 27 | 9 |  | 27 | 0.333 |
| אמריקה ואוקיאניה |  |  | 8 | 2 |  | 8 | 0.250 |
| שאר אירופה |  |  | 8 | 3 |  | 8 | 0.375 |
| אסיה ב.צ.נ. |  |  | 7 | 2 |  | 7 | 0.286 |

## Relationship to GDP and Passport Features

| comparison | rows | pearson | spearman |
| --- | --- | --- | --- |
| antisemitism_score_vs_final_origin_gdp_per_capita_ppp | 1604394 | -0.498 | -0.301 |
| antisemitism_score_vs_gdp_gap_ratio | 1604394 | -0.507 | -0.428 |
| antisemitism_score_vs_gdp_gap_absolute | 1604394 | 0.486 | 0.386 |
| antisemitism_score_vs_passport_strength_score | 1035009 | -0.314 | -0.221 |

The antisemitism score is conceptually distinct from GDP and passport strength, but it is not completely independent. Some overlap is expected because country institutions, political culture, income level, and international integration are intertwined. The feature should therefore be interpreted as a social/political context variable rather than as a clean causal exposure.

### Divergent Country Cases

| origin_country | origin_country_iso3 | rows | antisemitism_score | median_gdp | median_gap_ratio | gdp_pctile | antisemitism_pctile | divergence_type |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| יוון | GRC | 356 | 69.000 | 31107.932 | 0.949 | 0.710 | 0.915 | high_gdp_high_antisemitism |
| ארה"ב | USA | 89845 | 9.000 | 59767.607 | 1.616 | 0.952 | 0.069 | high_gdp_low_antisemitism |
| בריטניה | GBR | 18760 | 8.000 | 47065.041 | 1.246 | 0.790 | 0.046 | high_gdp_low_antisemitism |
| קנדה | CAN | 11558 | 14.000 | 52607.514 | 1.422 | 0.887 | 0.138 | high_gdp_low_antisemitism |
| אוסטרליה | AUS | 4759 | 14.000 | 51610.116 | 1.372 | 0.855 | 0.138 | high_gdp_low_antisemitism |
| איטליה | ITA | 3471 | 20.000 | 48034.111 | 1.262 | 0.806 | 0.262 | high_gdp_low_antisemitism |
| הולנד | NLD | 2605 | 5.000 | 56668.238 | 1.633 | 0.935 | 0.031 | high_gdp_low_antisemitism |
| שבדיה | SWE | 1209 | 4.000 | 48951.887 | 1.465 | 0.823 | 0.015 | high_gdp_low_antisemitism |
| דנמרק | DNK | 728 | 9.000 | 52189.575 | 1.757 | 0.871 | 0.069 | high_gdp_low_antisemitism |
| פינלנד | FIN | 413 | 15.000 | 42623.360 | 1.329 | 0.774 | 0.177 | high_gdp_low_antisemitism |
| צ'כיה | CZE | 361 | 13.000 | 39384.200 | 1.030 | 0.726 | 0.100 | high_gdp_low_antisemitism |
| ניו-זילנד | NZL | 333 | 14.000 | 39932.327 | 1.108 | 0.742 | 0.138 | high_gdp_low_antisemitism |
| נורבגיה | NOR | 267 | 15.000 | 72458.881 | 2.267 | 1.000 | 0.177 | high_gdp_low_antisemitism |
| בלארוס | BLR | 33109 | 38.000 | 10038.106 | 0.332 | 0.290 | 0.762 | low_gdp_high_antisemitism |
| פרו | PER | 2793 | 38.000 | 8540.107 | 0.262 | 0.258 | 0.762 | low_gdp_high_antisemitism |

## Outcome Pattern

| antisemitism_level | rows | leavers | median_score | min_score | max_score | departure_rate |
| --- | --- | --- | --- | --- | --- | --- |
| Lower antisemitic-attitude environment | 144461 | 40152 | 9.000 | 3.000 | 19.000 | 0.278 |
| Moderate environment | 1066708 | 187419 | 33.774 | 20.000 | 34.000 | 0.176 |
| Higher environment | 413951 | 68454 | 38.000 | 35.000 | 93.000 | 0.165 |

The descriptive chart is saved to `outputs/figures/pre_aliyah_antisemitism/departure_rate_by_antisemitism_level.png`.

## Interpretation

This feature adds a push-factor dimension that GDP does not capture: social hostility toward Jews in the origin environment. Higher antisemitic-attitude scores may represent stronger Jewish-security motivations for Aliyah and potentially different expectations about staying in Israel. At the same time, the descriptive association cannot distinguish antisemitism exposure from confounders such as region, migration wave, age composition, family networks, economic opportunity, or passport mobility.

## Academic Caution

This feature is usable as a transparent contextual feature, but it should be described carefully in the thesis. For pre-2014 Aliyah cohorts, the ADL measure is a nearest-available country-context proxy, not a contemporaneous pre-Aliyah measurement. The feature is strongest for descriptive comparisons and robustness/supplementary analysis; causal claims are not warranted.
