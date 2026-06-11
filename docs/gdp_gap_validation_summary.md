# GDP-Gap Validation Summary

## Bottom Line

The departure rate changed from `18.14%` in the raw GDP population to `18.67%` in the GDP-gap population because the GDP-gap analysis applies a stricter denominator. It excludes `181,983` rows that were present in raw GDP analysis but lacked Israel GDP for the aligned pre-Aliyah GDP window.

This is an expected filtering effect, not evidence of duplicated row loss or failed joins. However, the exclusion is not random: the excluded rows have a lower departure rate (`13.97%`) than the GDP-gap included rows (`18.67%`), so the filter mechanically raises the observed departure rate.

## Population Counts

| Population | Rows | Stayers | Leavers | Departure rate | Retained from original |
|---|---:|---:|---:|---:|---:|
| Original cleaned dataset | 1,628,784 | 1,332,537 | 296,247 | 18.19% | 100.00% |
| Raw GDP population | 1,607,587 | 1,316,003 | 291,584 | 18.14% | 98.70% |
| GDP-gap population | 1,425,604 | 1,159,437 | 266,167 | 18.67% | 87.53% |

## Exact Filter Difference

Rows included in raw GDP but excluded from GDP-gap: `181,983`.

All of these rows have `final_origin_gdp_per_capita_ppp` present but have missing `final_israel_gdp_per_capita_ppp`, `final_gdp_gap_ratio`, and `final_gdp_gap_absolute`. The reason is the 3-year pre-Aliyah alignment for 1990: Israel's World Bank PPP GDP is unavailable for 1987-1989, while Maddison historical origin GDP exists for historical entities.

Composition of the excluded rows:

- `181,983` rows are Aliyah year 1990.
- `181,939` rows are Former USSR (`בריה"מ`).
- All excluded rows use `maddison_historical` origin GDP.
- Excluded leavers: `25,417`; excluded stayers: `156,566`.

## Bias Test

The excluded rows are systematically different. They are a concentrated 1990 historical-country cohort, overwhelmingly Former USSR, and have a lower departure rate (`13.97%`) than the GDP-gap included population (`18.67%`). Therefore the 18% to 19% shift is caused by selective exclusion of a lower-departure subgroup, not by a change in outcome coding.

## Calculation Logic

Manual validation samples in `data/processed/gdp_gap_validation_audit.csv` recompute:

- `GDP ratio = origin GDP / Israel GDP`
- `GDP gap = Israel GDP - origin GDP`

All sampled ratios and gaps match the stored values. No duplicate immigrant IDs were found in the immigrant, base GDP, or harmonized GDP tables.

Important caveat: GDP-gap rows include both `world_bank` and `maddison_historical` source types. For historical-origin rows, origin GDP comes from Maddison while Israel GDP comes from the World Bank PPP series. This is transparent in `gdp_source`, but it should be described as a measurement limitation because the PPP definitions/source systems are not identical.

## Academic Recommendation

The GDP-gap feature is usable as a filtered descriptive feature if the thesis/report explicitly states the filtered population and the non-random exclusion of 1990 historical rows lacking Israel GDP. It should not be presented as using the exact same denominator as the raw GDP analysis.

Recommended wording: "GDP-gap analyses are restricted to immigrants with both origin GDP and Israel GDP available for the aligned pre-Aliyah window. This excludes a large 1990 historical-country cohort, mainly Former USSR, whose departure rate is lower than the included sample; therefore GDP-gap departure rates are not directly comparable to raw GDP rates without this denominator caveat."

## Output Files

- `data/processed/gdp_gap_validation_audit.csv`
- `data/processed/gdp_gap_population_comparison.csv`
- `data/processed/gdp_gap_exclusion_analysis.csv`
- `data/processed/gdp_gap_population_composition_detail.csv`
- `outputs/figures/gdp_gap_validation/inclusion_exclusion_departure_rates.png`
