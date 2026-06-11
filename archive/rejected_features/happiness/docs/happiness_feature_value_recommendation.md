# Happiness Feature Value Recommendation

## Main Question

Does origin-country quality of life provide information about departure behavior beyond economic development?

## Redundancy Assessment

Correlations are computed only among rows with a valid pre-Aliyah or same-year happiness score.

| Comparison | n | Pearson | Spearman |
|---|---:|---:|---:|
| GDP per capita PPP | 367,729 | 0.867 | 0.853 |
| GDP-gap ratio | 367,729 | 0.875 | 0.858 |
| GDP-gap absolute | 367,729 | -0.871 | -0.838 |
| Antisemitism Environment Index | 368,898 | -0.547 | -0.566 |
| Passport Strength | 368,233 | 0.789 | 0.731 |

Happiness is positively related to GDP and passport strength, but not perfectly redundant in the covered modern subset. The problem is that the covered subset is too temporally selective to represent the full immigration cohort.

## Conceptual Differentiation

- **GDP** captures material economic development and average income.
- **GDP-gap** captures economic similarity or distance between the origin country and Israel.
- **Happiness** captures subjective life evaluation, which may reflect social support, trust, institutions, freedom, perceived corruption, health, and broader quality of life.

Conceptually, happiness is attractive because it measures lived quality of life rather than income alone. But empirically, it is also partly explained by log GDP, social support, healthy life expectancy, freedom, generosity, and corruption in the WHR framework. This makes it a broad development-context measure, not a sharply distinct migration mechanism.

## Recommendation

**Remove.**

Reason: expected valid pre-Aliyah coverage is only 22.69%, with 1,259,283 missing rows. The missingness is systematic by time period and historical-country status, not random. Because using post-Aliyah happiness scores would create temporal leakage, this feature is not academically safe as a core or supplementary thesis feature under the current source constraints.

The feature could be mentioned briefly as a rejected candidate: conceptually interesting, but excluded because public happiness data do not provide sufficient historical coverage for the main immigration cohorts.
