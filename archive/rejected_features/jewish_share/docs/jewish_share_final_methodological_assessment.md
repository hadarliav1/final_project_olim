# Jewish Share Final Methodological Assessment

## Research Question

The intended question was:

> Does the probability of being Jewish in an origin country at the time of Aliyah relate to the probability of later departure from Israel?

This memo assesses whether the current Jewish Share / Jewish Rarity feature can validly answer that question.

## 1. Can a True Historical Jewish-Share Feature Realistically Be Built?

In principle, a true feature would require a country-year panel with:

- country or historical entity
- year
- Jewish population
- total population
- consistent definitions across 1990-2022

The best Jewish-population source family is the American Jewish Year Book / Sergio DellaPergola World Jewish Population series, archived through the Berman Jewish DataBank. This source is academically credible and contains repeated country estimates, but it is not available locally as a clean structured country-year dataset covering every origin country from 1990-2022. Many years are available as reports/PDFs rather than a reproducible rectangular panel.

World Bank WDI provides strong annual total-population coverage for modern countries from 1960 onward, but it does not solve the Jewish-population numerator and does not fully solve historical entities such as USSR, Yugoslavia, Czechoslovakia, East Germany, and West Germany.

Conclusion: **a true historical Jewish-share feature may be possible only through a substantial archival extraction project from AJYB/Berman DataBank reports, plus careful definition harmonization. It is not realistically available as a clean reproducible feature with the current data.**

Source evidence:

- Berman Jewish DataBank indexes DellaPergola/AJYB World Jewish Population studies, including recent and historical reports: https://www.jewishdatabank.org/databank/search-results/?search=world+jewish+population+
- AJYB/DellaPergola reports describe the long-running world Jewish population estimate series and its publication history through AJYB/Berman DataBank.
- World Bank WDI total population is annual and broad, but it is only the denominator source: https://data.worldbank.org/indicator/SP.POP.TOTL

## 2. Current Feature Construction

| Construction type | Rows | Share |
|---|---:|---:|
| Exact same-year source alignment | 204,285 | 12.54% |
| Historical country-year / historical-period match | 1,109,808 | 68.14% |
| 2020 snapshot approximation | 385,854 | 23.69% |
| Country + Aliyah-year for mostly 2020-2022 rows | 127,574 | 7.83% |
| Modern-country approximation | 25 | 0.0015% |
| Missing | 5,523 | 0.34% |

Major origins show the core problem:

| origin_country | origin_country_raw | jewish_share | source_year_used | assignment_method | jewish_community_reconstruction_method | rows | min_aliyah_year | max_aliyah_year | aliyah_year_count | min_source_year_gap | max_source_year_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| USSR | בריה"מ | 0.004 | 1990 | historical country-year match | historical_entity_direct | 562,002 | 1,990 | 2,022 | 31 | -32 | 0 |
| Russia | רוסיה | 0.0032 | 1990 | historical country-year match | historical_republic_direct | 214,748 | 1,990 | 2,019 | 30 | -29 | 0 |
| Russia | רוסיה | 0.00106 | 2020 | country + aliyah year | direct_country_2020_estimate | 59,703 | 2,020 | 2,022 | 3 | -2 | 0 |
| Ukraine | אוקראינה | 0.0072 | 1990 | historical country-year match | historical_republic_direct | 204,654 | 1,990 | 2,019 | 30 | -29 | 0 |
| Ukraine | אוקראינה | 0.00107 | 2020 | country + aliyah year | direct_country_2020_estimate | 21,301 | 2,020 | 2,022 | 3 | -2 | 0 |
| Belarus | בלארוס | 0.0073 | 1990 | historical country-year match | historical_republic_direct | 29,189 | 1,990 | 2,019 | 28 | -29 | 0 |
| Belarus | בלארוס | 0.0009 | 2020 | country + aliyah year | direct_country_2020_estimate | 3,920 | 2,020 | 2,022 | 3 | -2 | 0 |
| France | צרפת | 0.0094 | 2020 | 2020 snapshot approximation | direct_country_2020_estimate_post_aliyah | 75,607 | 1,990 | 2,019 | 30 | 1 | 30 |
| France | צרפת | 0.0094 | 2020 | country + aliyah year | direct_country_2020_estimate | 8,461 | 2,020 | 2,022 | 3 | -2 | 0 |
| United States | ארה"ב | 0.01732 | 2020 | 2020 snapshot approximation | direct_country_2020_estimate_post_aliyah | 78,965 | 1,990 | 2,019 | 30 | 1 | 30 |
| United States | ארה"ב | 0.01732 | 2020 | country + aliyah year | direct_country_2020_estimate | 10,880 | 2,020 | 2,022 | 3 | -2 | 0 |
| Argentina | ארגנטינה | 0.00399 | 2020 | 2020 snapshot approximation | direct_country_2020_estimate_post_aliyah | 24,624 | 1,990 | 2,019 | 30 | 1 | 30 |
| Argentina | ארגנטינה | 0.00399 | 2020 | country + aliyah year | direct_country_2020_estimate | 2,583 | 2,020 | 2,022 | 3 | -2 | 0 |
| Canada | קנדה | 0.0105 | 2020 | 2020 snapshot approximation | direct_country_2020_estimate_post_aliyah | 10,231 | 1,990 | 2,019 | 30 | 1 | 30 |
| Canada | קנדה | 0.0105 | 2020 | country + aliyah year | direct_country_2020_estimate | 1,327 | 2,020 | 2,022 | 3 | -2 | 0 |

For the United States, France, Canada, and Argentina, most pre-2020 immigrants receive a **2020 Jewish-share value**. For USSR/Russia/Ukraine/Belarus, the feature is stronger historically, because the pipeline uses source-backed 1990 historical estimates for many rows.

## 3. What Does the Current Feature Measure?

The feature does **not** consistently measure:

> Jewish share at the time of Aliyah.

It more accurately measures:

> A hybrid of source-backed historical Jewish share for FSU-style cohorts and modern/current Jewish presence for many non-FSU countries.

Because 2020 snapshot values are assigned to many 1990-2019 immigrants from major Western and Latin American origins, the feature cannot be interpreted as a clean pre-Aliyah historical exposure.

## 4. Comparison With Jewish Community Size

Conceptually:

- Jewish Community Size measures **absolute community scale**.
- Jewish Share / Rarity measures **minority density or rarity**.

These are different concepts. A country can have a large Jewish community but a small Jewish share.

Statistically, however, the Jewish Share / Rarity feature has weak incremental value. The representation audit found:

- Log residents per Jew Pearson with departure: -0.061
- Spearman with departure: 0.044
- Partial correlation controlling for log GDP: 0.083
- Partial correlation controlling for GDP, GDP-gap, passport strength, antisemitism, and Jewish community size: 0.047
- Quintile rates: 17.46; 16.29; 12.60; 22.07; 22.28

The relationship is weak and non-monotonic.

## 5. Unique Insight Beyond Existing Features

The feature is not simply GDP: Jewish share has weak direct correlation with GDP. But weak overlap does not automatically create thesis value. The tested rarity representations did not produce stable quintile or decile gradients, and the partial correlations after controls were small.

The observed patterns are better explained by origin-country composition than by a consistent rarity mechanism.

## 6. Decision

**C. Remove from Thesis.**

Rationale:

- Coverage is high, but temporal validity is not.
- Only 12.54% of rows are exact same-year aligned.
- A large non-FSU share relies on 2020 cross-sectional proxies.
- Alternative rarity formulations do not produce a stable relationship.
- Incremental signal beyond GDP, GDP-gap, passport strength, antisemitism, and Jewish Community Size is weak.
- Interpretation would require caveats so extensive that the feature would distract from stronger, cleaner features.

## 7. Could Future Data Rescue It?

Yes, but only with a different data foundation:

1. Extract country-year Jewish population estimates from AJYB/DellaPergola/Berman DataBank reports across 1990-2022.
2. Harmonize definitions: core vs connected vs enlarged vs eligible Jewish population.
3. Resolve historical entities explicitly.
4. Pair each numerator with a same-year total population denominator from either the same report or a historically valid population source.
5. Re-run robustness tests and country-composition checks.

Until that exists, the current feature is not scientifically defensible as a thesis feature answering the original pre-Aliyah rarity question.
