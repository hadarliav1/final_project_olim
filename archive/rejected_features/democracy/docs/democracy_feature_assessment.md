# Democracy Feature Assessment

## Validation

- Total rows: 1,628,784
- Covered rows: 1,063,765
- Missing rows: 565,019
- Coverage: 65.31%
- Exact origin-country + Aliyah-year matches: 1,063,765
- Approximations used: 0

The feature is temporally clean for covered rows: all covered rows are exact country-year matches. The major weakness is missingness for unsupported historical entities, especially USSR, Yugoslavia, and Czechoslovakia in the public V-Dem/OWID file.

## Departure Analysis

| Democracy level | Departure rate | n | Median GDP | Median GDP Gap |
|---|---:|---:|---:|---:|
| Low Democracy | 23.0% | 303,039 | $12,543 | 0.409 |
| Medium Democracy | 17.4% | 432,387 | $16,080 | 0.420 |
| High Democracy | 23.6% | 328,339 | $47,570 | 1.357 |

## Robustness

Tercile departure rates:

| group | sample_size | departure_rate_pct | median_democracy_score | monotonic_grouping |
| --- | --- | --- | --- | --- |
| tercile_1 | 354,588 | 23.0837 | 0.2440 | False |
| tercile_2 | 354,588 | 16.6058 | 0.4480 | False |
| tercile_3 | 354,589 | 22.9937 | 0.8640 | False |

Quintile departure rates:

| group | sample_size | departure_rate_pct | median_democracy_score | monotonic_grouping |
| --- | --- | --- | --- | --- |
| quintile_1 | 212,753 | 18.4054 | 0.2060 | False |
| quintile_2 | 212,753 | 25.8784 | 0.3200 | False |
| quintile_3 | 212,753 | 17.2416 | 0.4480 | False |
| quintile_4 | 212,753 | 19.3713 | 0.6230 | False |
| quintile_5 | 212,753 | 23.5752 | 0.8740 | False |

Continuous democracy-score correlation with departure:

- Pearson: 0.017
- Spearman: 0.008

## Overlap With Existing Features

| comparison_feature | n | pearson | spearman |
| --- | --- | --- | --- |
| GDP per capita PPP | 1,043,290 | 0.6267 | 0.5411 |
| GDP Gap ratio | 1,043,290 | 0.7015 | 0.5655 |
| Jewish Community Size log | 1,058,875 | 0.4220 | 0.3819 |
| Passport Strength | 1,056,051 | 0.5161 | 0.4079 |
| Antisemitism Environment Index | 1,060,399 | -0.3637 | -0.1315 |

Democracy overlaps with GDP and GDP Gap but is not identical. However, coverage loss due to historical entities is substantial and the relationship should be interpreted only among covered country-year rows.

## Recommendation

**Appendix Feature.**

Rationale: the feature has strong temporal validity where covered, excellent source credibility, and no modern snapshot approximations. But missingness is too high for a core full-cohort feature because unsupported historical entities remove a large share of the 1990s/FSU immigration population. It is more defensible than Jewish Share temporally, but less complete than GDP/GDP Gap.
