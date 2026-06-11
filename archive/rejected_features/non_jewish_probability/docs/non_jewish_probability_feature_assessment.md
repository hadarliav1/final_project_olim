# Non-Jewish Probability Feature Assessment

## Validation

- Total rows: 1,628,784
- Covered rows: 1,623,261
- Missing rows: 5,523
- Coverage: 99.66%
- Direct-source rows: 1,237,435
- Reconstructed rows: 1,115,310
- Approximated rows: 385,879
- Duplicate immigrant IDs: 0
- Invalid probability/share rows: 0

## Departure Pattern

| Jewish-share environment | Departure rate | n | Median GDP |
|---|---:|---:|---:|
| Very low Jewish share | 4.2% | 102,341 | $874 |
| Low Jewish share | 27.0% | 70,044 | $14,955 |
| Moderate Jewish share | 19.4% | 1,009,921 | $11,214 |
| High Jewish share | 17.1% | 440,955 | $16,757 |

The highest observed departure rate is in **Low Jewish share** at 27.0%. The lowest is in **Very low Jewish share** at 4.2%, a spread of 22.8 percentage points.

## Overlap With Existing Features

- Jewish Community Size: Pearson -0.318, Spearman -0.425
- GDP per capita PPP: Pearson -0.099, Spearman -0.170
- GDP-gap ratio: Pearson -0.114, Spearman -0.166
- Antisemitism Environment Index: Pearson 0.360, Spearman -0.316
- Passport Strength: Pearson -0.065, Spearman -0.089

## Redundancy Assessment

Non-Jewish probability is not identical to Jewish Community Size: one measures population share, while the other measures absolute community scale. However, it is a deterministic transformation of Jewish share and therefore should not be presented as an independent construct from Jewish density.

It adds interpretability by translating Jewish share into an intuitive probability: the chance that a randomly selected person in the origin country was not Jewish. Its analytical value is strongest as a context or robustness companion to Jewish Community Size, not as a separate core explanatory feature.

## Recommendation

**Supplementary Feature.**

Use this feature only if the thesis needs an intuitive share/density framing. Otherwise, Jewish Community Size remains the cleaner primary feature. Do not include both as separate core features in the same model without careful multicollinearity handling.
