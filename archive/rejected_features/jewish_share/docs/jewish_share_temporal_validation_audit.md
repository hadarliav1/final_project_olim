# Jewish Share Temporal Validation Audit

## Assignment Method Coverage

| assignment_method | rows | percentage |
| --- | --- | --- |
| historical country-year match | 1,109,808 | 68.1372 |
| 2020 snapshot approximation | 385,854 | 23.6897 |
| country + aliyah year | 127,574 | 7.83247 |
| missing | 5,523 | 0.339087 |
| modern-country approximation | 25 | 0.00153489 |

## Temporal Distance From Aliyah Year

| temporal_distance_bucket | rows | percentage |
| --- | --- | --- |
| within +/-1 year | 390,096 | 23.9501 |
| within +/-5 years | 391,215 | 24.0188 |
| within +/-10 years | 338,018 | 20.7528 |
| within +/-20 years | 242,308 | 14.8766 |
| 20+ years away | 261,677 | 16.0658 |
| missing | 5,470 | 0.335833 |

## Major Origin Audit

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

## Direct Answer

Did every immigrant receive a Jewish-share value corresponding to the Aliyah year?

**No.**

Rows with exact same-year source alignment: 204,285 (12.54%).

The feature was largely constructed from a mix of:

- 1990 historical estimates for USSR and Soviet successor republics: 1,109,808 rows (68.14%)
- 2020 country snapshot approximations for non-historical/direct modern countries: 385,854 rows (23.69%)
- Rare modern-country successor approximations: 25 rows (0.00%)
- Missing values: 5,523 rows (0.34%)

## Classification

**C. Mostly modern-country proxy.**

Reason: the feature is not a true country + Aliyah-year panel. It has strong source-backed historical coverage for USSR-style cohorts, but a large share of non-FSU rows use the 2020 AJYB/DellaPergola-derived country snapshot. Therefore it should not be interpreted as a precise pre-Aliyah historical Jewish-share feature for every immigrant.
