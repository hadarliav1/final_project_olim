# GDP-Gap Historical Reconstruction Summary

## Bottom Line

The original GDP-gap layer excluded historical cohorts because it used Maddison for reconstructed historical origin GDP but still required World Bank Israel GDP for the same aligned pre-Aliyah window. For the 1990 cohort, the required Israel reference years are 1987-1989; World Bank PPP GDP coverage in the existing feature layer starts at 1991 Aliyah coverage, while Maddison contains Israel `gdppc` for those years.

The repaired GDP-gap layer uses source-matched comparisons:

- Modern rows: World Bank origin GDP with World Bank Israel GDP.
- Historical rows: Maddison origin GDP with Maddison Israel GDP.

This recovers `181,983` GDP-gap rows, including `181,939` Former USSR rows. GDP-gap coverage rises from `1,425,604` rows to `1,607,587` rows, and missing GDP-gap rows fall from `203,180` to `21,197`. The inclusion rate increases from `87.53%` to `98.70%`, a `11.17%` point gain.

## Impact on Departure Rates

| Population | Covered rows | Missing rows | Departure rate |
|---|---:|---:|---:|
| Original cleaned immigrant dataset | 1,628,784 | 0 | 18.19% |
| Raw GDP denominator | 1,607,587 | 21,197 | 18.14% |
| Old GDP-gap denominator | 1,425,604 | 203,180 | 18.67% |
| New source-matched GDP-gap denominator | 1,607,587 | 21,197 | 18.14% |

The old 18% versus 19% discrepancy narrows after reconstruction. The new GDP-gap departure rate is `18.14%`, much closer to the raw GDP denominator rate of `18.14%` because the lower-departure 1990 historical cohort is no longer unnecessarily excluded. The recovered rows have a departure rate of `13.97%`.

## Maddison Israel Coverage

Maddison Project Database 2023 includes Israel as `ISR`. The available non-missing Israel `gdppc` years span `1` to `2022`. The required Israel source years for this project span `1987` to `2021`. The required historical Aliyah windows are complete in `data/features/israel_historical_gdp_maddison.csv`.

Measurement unit: real GDP per capita in 2011 international dollars. This is the same `gdppc` field already used for historical origin-country reconstruction. It is not identical to the World Bank constant 2021 PPP series, which is why the updated feature avoids Maddison-origin / World-Bank-Israel mixing.

## Why This Is Not Statistical Imputation

No interpolation, mean imputation, forward fill, backward fill, or copied World Bank values were used. Israel GDP is reconstructed by direct source lookup from Maddison for the same pre-Aliyah reference years used by the historical origin GDP layer. The 3-year values are averaged only as part of the existing pre-Aliyah alignment rule.

## Source Consistency

The new feature table records `source_matching_flag`, `origin_gdp_gap_source_type`, `origin_reference_year_used`, `israel_reference_year_used`, and `measurement_unit`. Historical rows are flagged as `maddison_origin_maddison_israel`; modern rows are flagged as `world_bank_origin_world_bank_israel`.

The validation table confirms:

- invalid or zero GDP values after reconstruction: `0`
- historical source-matched rows after reconstruction: `564,228`
- World Bank source-matched rows after reconstruction: `1,043,359`

## Remaining Limitations

Maddison and World Bank remain different PPP systems, so comparisons should be interpreted within source-matched strata or with source controls where relevant. Historical countries remain transparent rather than being forced into modern successor states. Rows with unresolved or unsupported origin GDP remain missing; this reconstruction only repairs Israel-side historical coverage where a historical-origin GDP source already exists.

## Output Files

- `data/features/israel_historical_gdp_maddison.csv`
- `data/features/gdp_gap_features_harmonized.csv`
- `data/processed/gdp_gap_reconstruction_validation.csv`
- `outputs/figures/gdp_gap_validation/gdp_gap_historical_reconstruction_coverage.png`
