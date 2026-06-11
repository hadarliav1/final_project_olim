# Passport Strength Validation Summary

Status: visualization and feature-value assessment, not a finalized thesis production feature.

## Coverage

- Total immigrant rows: 1,628,784
- Passport-matched rows before invalid zero exclusion: 1,038,202
- Valid rows used in visuals: 1,000,502
- Valid coverage rate: 61.43%
- Missing passport rows: 590,582
- Invalid Henley zero rows excluded: 37,700
- Valid DEMIG rows: 577,824
- Valid Henley rows: 422,678
- Approximated rows: 0
- Reconstructed rows: 0

No silent imputation was used. The current visualization uses source-backed rows only and excludes Henley zero scores because prior validation showed those values are structurally implausible for many modern passports.

## Historical Entities

| origin_country | total_rows | matched_rows | valid_rows | missing_rows | min_year | max_year |
| --- | --- | --- | --- | --- | --- | --- |
| בריה"מ | 562002 | 0 | 0 | 562002 | 1990 | 2022 |
| יוגוסלביה | 1954 | 0 | 0 | 1954 | 1990 | 2021 |
| צ'כוסלובקיה | 272 | 0 | 0 | 272 | 1990 | 2009 |
| גרמניה המערבית | 28 | 0 | 0 | 28 | 1996 | 2002 |
| גרמניה המזרחית | 4 | 0 | 0 | 4 | 1996 | 2006 |

## Missing Countries

| origin_country | rows | min_year | max_year |
| --- | --- | --- | --- |
| בריה"מ | 562002 | 1990 | 2022 |
| רומניה | 5687 | 1990 | 2005 |
| אתיופיה | 4167 | 1990 | 1990 |
| ונצואלה | 2643 | 1990 | 2022 |
| ארגנטינה | 2104 | 1990 | 1990 |
| יוגוסלביה | 1954 | 1990 | 2021 |
| קובה | 1666 | 1990 | 2022 |
| ארה"ב | 1599 | 1990 | 1990 |
| צרפת | 949 | 1990 | 1990 |
| תימן | 931 | 1990 | 2021 |
| בולגריה | 869 | 1990 | 1990 |
| אירן | 614 | 1990 | 1990 |
| בריטניה | 483 | 1990 | 1990 |
| מולדביה | 472 | 1990 | 2007 |
| הונגריה | 372 | 1990 | 1990 |

## Missing Years

| aliyah_year | rows |
| --- | --- |
| 1990 | 197403 |
| 1991 | 146653 |
| 1994 | 67569 |
| 1993 | 66319 |
| 1992 | 65197 |
| 1995 | 38583 |
| 1996 | 1094 |
| 1999 | 785 |
| 1997 | 754 |
| 2006 | 612 |
| 2000 | 580 |
| 2007 | 472 |
| 1998 | 460 |
| 2001 | 421 |
| 2005 | 294 |

## Invalid Zero Rows

| origin_country | origin_country_iso3 | aliyah_year | rows |
| --- | --- | --- | --- |
| אתיופיה | ETH | 2007 | 3620 |
| ארה"ב | USA | 2009 | 3583 |
| רוסיה | RUS | 2007 | 3398 |
| רוסיה | RUS | 2009 | 3323 |
| ארה"ב | USA | 2007 | 2804 |
| צרפת | FRA | 2007 | 2742 |
| צרפת | FRA | 2009 | 1888 |
| אוקראינה | UKR | 2009 | 1690 |
| אוקראינה | UKR | 2007 | 1506 |
| בריטניה | GBR | 2009 | 846 |
| בריטניה | GBR | 2007 | 664 |
| קנדה | CAN | 2009 | 461 |
| אוזבקיסטאן | UZB | 2007 | 456 |
| בלארוס | BLR | 2009 | 428 |
| בלארוס | BLR | 2007 | 383 |

## Overlap With GDP

- Pearson passport-GDP correlation: 0.860
- Spearman passport-GDP correlation: 0.826

This is high enough to raise multicollinearity concerns. Passport strength should be positioned as a supplementary mobility/access feature rather than a core independent economic feature.

Figure: `outputs/figures/pre_aliyah_passport/passport_strength_visual.png`
