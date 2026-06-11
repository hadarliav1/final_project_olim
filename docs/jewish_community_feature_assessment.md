# Jewish Community Size Feature Assessment

## Validation

- Total rows: 1,628,784
- Covered rows: 1,623,314
- Missing rows: 5,470
- Direct-source rows: 1,237,435
- Reconstructed/historical rows: 1,115,310
- Approximated rows: 385,879
- Coverage: 99.66%
- Duplicate immigrant IDs: 0
- Invalid population-size rows: 0
- Invalid share rows: 0

## Departure Pattern

| Group | Departure rate | n | Median GDP | Median antisemitism |
|---|---:|---:|---:|---:|
| Small Jewish communities | 10.8% | 145,223 | $1,279 | 23.0 |
| Medium Jewish communities | 17.5% | 192,858 | $11,493 | 34.0 |
| Large Jewish communities | 19.1% | 1,285,233 | $11,214 | 33.8 |

The highest observed departure rate is in **Large Jewish communities** at 19.1%. The lowest is in **Small Jewish communities** at 10.8%, a spread of 8.3 percentage points.

## Major Jewish-Origin Communities

The second visualization identifies the 10 represented origins with the largest Jewish community estimates among origins with at least 1,000 immigrants. These selected origins represent the bulk of the analyzed cohort and help explain which real-world communities drive the aggregate small/medium/large pattern. They are selected by community size, not by extreme departure rates.

## Overlap With Existing Features

Using log Jewish population size:

- GDP per capita PPP: Pearson 0.288, Spearman 0.095
- GDP-gap ratio: Pearson 0.440, Spearman 0.356
- Antisemitism Environment Index: Pearson -0.017, Spearman -0.101
- Passport Strength: Pearson 0.089, Spearman -0.279

The feature is not a close duplicate of GDP or passport strength. Its relationship with GDP-gap is moderate, likely because large historical Jewish communities in this cohort are concentrated in origin environments that differ economically from Israel.

## Interpretation

Jewish community size captures the scale of Jewish life in the origin country: community density, institutions, social networks, and potential alternative Jewish communal anchors outside Israel. It does not measure individual religiosity, Zionist ideology, household ties, or personal attachment to Israel.

The result is descriptive. Departure-rate differences across community-size groups may reflect country composition, migration period, selection into Aliyah, socioeconomic differences, or diaspora network effects. The feature should not be interpreted causally without additional modeling and sensitivity checks.

## Recommendation

**Core Feature.**

The evidence supports inclusion as a meaningful feature, with a clear caveat about temporal measurement. Coverage is high (99.66%), historical entities are handled explicitly, and overlap with GDP is modest. The main risk is that non-FSU historical timing is approximated from a 2020 source panel.
