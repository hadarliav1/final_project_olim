# Cohort Integrity Report

Build timestamp: 2026-06-03T00:06:05

## Bottom Line

Should the final modeling dataset remain restricted to the 1990-2022 cohort?

**YES.**

The thesis cohort definition previously excluded Aliyah years 2023-2025. The current `master_analysis_dataset.csv` is a broad consolidated source with `1,714,999` rows and includes `86,215` rows from 2023-2025. Therefore it should not be used unfiltered for modeling.

## Cohort Row Counts

- 1990-2022: `1,628,784`
- 2023: `47,310`
- 2024: `32,732`
- 2025: `6,173`

The original Hebrew Aliyah-year column and ZIP-derived `aliyah_year` disagree in `0` rows.

## Row Count By Aliyah Year

| Aliyah year | Rows | Cohort |
| --- | ---: | --- |
| 1990 | 197,403 | approved_1990_2022 |
| 1991 | 174,623 | approved_1990_2022 |
| 1992 | 76,262 | approved_1990_2022 |
| 1993 | 76,776 | approved_1990_2022 |
| 1994 | 79,569 | approved_1990_2022 |
| 1995 | 76,441 | approved_1990_2022 |
| 1996 | 71,020 | approved_1990_2022 |
| 1997 | 66,786 | approved_1990_2022 |
| 1998 | 57,526 | approved_1990_2022 |
| 1999 | 77,362 | approved_1990_2022 |
| 2000 | 60,991 | approved_1990_2022 |
| 2001 | 44,329 | approved_1990_2022 |
| 2002 | 35,006 | approved_1990_2022 |
| 2003 | 24,755 | approved_1990_2022 |
| 2004 | 22,782 | approved_1990_2022 |
| 2005 | 23,162 | approved_1990_2022 |
| 2006 | 21,290 | approved_1990_2022 |
| 2007 | 20,285 | approved_1990_2022 |
| 2008 | 16,261 | approved_1990_2022 |
| 2009 | 17,127 | approved_1990_2022 |
| 2010 | 19,259 | approved_1990_2022 |
| 2011 | 19,411 | approved_1990_2022 |
| 2012 | 19,013 | approved_1990_2022 |
| 2013 | 20,273 | approved_1990_2022 |
| 2014 | 27,847 | approved_1990_2022 |
| 2015 | 31,913 | approved_1990_2022 |
| 2016 | 27,789 | approved_1990_2022 |
| 2017 | 29,491 | approved_1990_2022 |
| 2018 | 30,547 | approved_1990_2022 |
| 2019 | 35,773 | approved_1990_2022 |
| 2020 | 22,064 | approved_1990_2022 |
| 2021 | 28,829 | approved_1990_2022 |
| 2022 | 76,819 | approved_1990_2022 |
| 2023 | 47,310 | excluded_2023 |
| 2024 | 32,732 | excluded_2024 |
| 2025 | 6,173 | excluded_2025 |

## Post-Aliyah Feature Build Scope

The post-Aliyah ZIP table `all_features_by_id.csv.zip` has `1,714,999` rows with Aliyah years `1990-2025`.

Was it built only on the approved analytical cohort 1990-2022?

**NO**. It includes:

- 2023 rows: `47,310`
- 2024 rows: `32,732`
- 2025 rows: `6,173`

## Post-Aliyah Feature Coverage

| Feature | Rows covered | Aliyah year range covered | Excluded years appear | 2023 covered | 2024 covered | 2025 covered |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| leave_year | 322,662 | 1990-2025 | YES | 15,184 | 9,570 | 1,661 |
| macro_window_end_year | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| inflation_pct_at_aliyah | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| unemployment_pct_at_aliyah | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| avg_inflation_pct_first5yr | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| avg_unemployment_pct_first5yr | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| inflation_pct_at_window_end | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| unemployment_pct_at_window_end | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| inflation_trend_improving | 1,661,019 | 1990-2024 | YES | 36,453 | 24,139 | 0 |
| unemployment_trend_improving | 1,661,019 | 1990-2024 | YES | 36,453 | 24,139 | 0 |
| age_at_aliyah | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| profession_bucket | 1,712,261 | 1990-2025 | YES | 47,082 | 32,621 | 6,149 |
| emp_weight_age | 1,290,911 | 1990-2025 | YES | 37,084 | 26,282 | 5,253 |
| emp_weight_sex | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| emp_weight_profession | 1,712,261 | 1990-2025 | YES | 47,082 | 32,621 | 6,149 |
| emp_weight_family | 1,714,979 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| implied_employability_score | 1,290,899 | 1990-2025 | YES | 37,084 | 26,281 | 5,253 |
| num_services_used | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| n_services_scored | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| mean_service_typicality | 556,713 | 1990-2025 | YES | 8,218 | 4,530 | 822 |
| mean_service_typicality_filled | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_voucher_less_courses | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_employment_promotion | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_employment_center_referral | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_voucher_request | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_supplementary_courses_aid | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_income_guarantee | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_artist_aid | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_advanced_hebrew | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_entrepreneurship_request | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| used_student_authority | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_voucher_less_courses | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_employment_promotion | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_employment_center_referral | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_voucher_request | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_supplementary_courses_aid | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_income_guarantee | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_artist_aid | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_advanced_hebrew | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_entrepreneurship_request | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |
| typicality_student_authority | 1,714,999 | 1990-2025 | YES | 47,310 | 32,732 | 6,173 |

## Modeling Dataset Recommendation

Use `master_analysis_dataset.csv` only after filtering to `aliyah_year` or `שנת עליה` between 1990 and 2022.

Recommended scope:

- Correlation analysis: 1990-2022 only
- Propensity score modeling: 1990-2022 only
- Hazard modeling: 1990-2022 only

## Justification

The pre-Aliyah feature-engineering work and historical-source validation were built on `data/processed/immigrants_clean_pre_2023.csv`, which has `1,628,784` rows and Aliyah years `1990-2022`. The current master includes newer 2023-2025 rows because it was anchored to the full original dataset and ZIP feature file. Including those rows in models would violate the established thesis cohort definition and mix rows that were not part of the approved pre-Aliyah feature construction denominator.

The master can remain a consolidated repository-level dataset, but the final modeling dataset should be the 1990-2022 filtered analytical cohort.
