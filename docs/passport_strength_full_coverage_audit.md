# Passport Strength Full Coverage Audit

## Coverage Breakdown

Current visualization coverage is based on the existing passport redundancy analysis sample after excluding structurally invalid Henley zero rows.

- Current valid rows: 1,000,502
- Current coverage: 61.43%
- Current missing/invalid rows: 628,282

Detailed missing outputs:

- `data/processed/passport_strength_missing_by_country.csv`
- `data/processed/passport_strength_missing_by_year.csv`
- `data/processed/passport_strength_top30_missing_origin_countries.csv`
- `data/processed/passport_strength_top30_missing_aliyah_years.csv`

### Top Missing Countries

country_of_origin                             source_type  count  min_year  max_year
           בריה"מ not_in_current_passport_analysis_sample 562002      1990      2022
            רוסיה            invalid_henley_zero_excluded   6721      2007      2009
            ארה"ב            invalid_henley_zero_excluded   6387      2007      2009
           רומניה not_in_current_passport_analysis_sample   5687      1990      2005
             צרפת            invalid_henley_zero_excluded   4630      2007      2009
          אתיופיה not_in_current_passport_analysis_sample   4167      1990      1990
          אתיופיה            invalid_henley_zero_excluded   3870      2007      2009
         אוקראינה            invalid_henley_zero_excluded   3196      2007      2009
          ונצואלה not_in_current_passport_analysis_sample   2643      1990      2022
         ארגנטינה not_in_current_passport_analysis_sample   2104      1990      1990
        יוגוסלביה not_in_current_passport_analysis_sample   1954      1990      2021
             קובה not_in_current_passport_analysis_sample   1666      1990      2022
            ארה"ב not_in_current_passport_analysis_sample   1599      1990      1990
          בריטניה            invalid_henley_zero_excluded   1510      2007      2009
          מולדביה            invalid_henley_zero_excluded   1130      2008      2012
             צרפת not_in_current_passport_analysis_sample    949      1990      1990
             תימן not_in_current_passport_analysis_sample    931      1990      2021
          בולגריה not_in_current_passport_analysis_sample    869      1990      1990
       אוזבקיסטאן            invalid_henley_zero_excluded    839      2007      2009
           בלארוס            invalid_henley_zero_excluded    811      2007      2009
             קנדה            invalid_henley_zero_excluded    795      2007      2009
          גאורגיה            invalid_henley_zero_excluded    663      2007      2009
         ארגנטינה            invalid_henley_zero_excluded    639      2007      2009
             אירן not_in_current_passport_analysis_sample    614      1990      1990
            ברזיל            invalid_henley_zero_excluded    555      2007      2009
            דרא"פ            invalid_henley_zero_excluded    531      2007      2009
          בריטניה not_in_current_passport_analysis_sample    483      1990      1990
          מולדביה not_in_current_passport_analysis_sample    472      1990      2007
          הונגריה not_in_current_passport_analysis_sample    372      1990      1990
        אזרביג'אן            invalid_henley_zero_excluded    368      2007      2009

### Top Missing Years

 aliyah_year                             source_type  count
        1990 not_in_current_passport_analysis_sample 197403
        1991 not_in_current_passport_analysis_sample 146653
        1994 not_in_current_passport_analysis_sample  67569
        1993 not_in_current_passport_analysis_sample  66319
        1992 not_in_current_passport_analysis_sample  65197
        1995 not_in_current_passport_analysis_sample  38583
        2007            invalid_henley_zero_excluded  19813
        2009            invalid_henley_zero_excluded  16980
        1996 not_in_current_passport_analysis_sample   1094
        1999 not_in_current_passport_analysis_sample    785
        1997 not_in_current_passport_analysis_sample    754
        2006 not_in_current_passport_analysis_sample    612
        2000 not_in_current_passport_analysis_sample    580
        2007 not_in_current_passport_analysis_sample    472
        1998 not_in_current_passport_analysis_sample    460
        2001 not_in_current_passport_analysis_sample    421
        2005 not_in_current_passport_analysis_sample    294
        2004 not_in_current_passport_analysis_sample    290
        2002 not_in_current_passport_analysis_sample    284
        2003 not_in_current_passport_analysis_sample    283
        2010            invalid_henley_zero_excluded    250
        2010 not_in_current_passport_analysis_sample    239
        2011            invalid_henley_zero_excluded    233
        2012            invalid_henley_zero_excluded    221
        2014 not_in_current_passport_analysis_sample    210
        2013 not_in_current_passport_analysis_sample    207
        2015 not_in_current_passport_analysis_sample    197
        2008            invalid_henley_zero_excluded    196
        2018 not_in_current_passport_analysis_sample    193
        2017 not_in_current_passport_analysis_sample    182

## Historical Entity Check

        entity  origin_labels   rows  covered_rows_current  missing_rows_current demig_historical_code
          USSR         בריה"מ 562002                     0                562002                   USR
   Former USSR         בריה"מ 562002                     0                562002                   USR
    Yugoslavia      יוגוסלביה   1954                     0                  1954                   YUG
Czechoslovakia    צ'כוסלובקיה    272                     0                   272                   CZV
  East Germany גרמניה המזרחית      4                     0                     4                   GDR
  West Germany גרמניה המערבית     28                     0                    28                   GFR

DEMIG does contain historical nationality-level rows for USSR, Yugoslavia, Czechoslovakia, East Germany, and West Germany. These were not covered in the current passport redundancy sample.

## DEMIG / Henley / IATA Integration Audit

               source_type   rows  countries min_year max_year                                                                                                                                 note
                     DEMIG 577824        127     1991     2005                                                                                                                                     
                    Henley 422678        130     2006     2022                                                                                                                                     
missing_or_invalid_current 628282        114     1990     2022                                                                                                                                     
                  IATA TIM      0          0     <NA>     <NA> IATA TIM is the underlying manual source cited by DEMIG; no standalone IATA feature rows are present in the current analysis sample.

IATA TIM appears as DEMIG's underlying source, not as a standalone integrated feature source in the current project files.

## Maximum Source-Backed Coverage Attempt

Rules used:

- Used current valid passport rows where already source-backed.
- Excluded structurally invalid Henley zero rows.
- Recovered missing rows only from DEMIG historical nationality/country values in the full DEMIG workbook.
- Required broad DEMIG destination coverage (`destination_rows_observed >= 100`) to avoid treating residual post-dissolution one-destination rows as valid historical passport coverage.
- Did not infer from GDP.
- Did not infer from successor states.
- Did not use statistical imputation.

Results:

- Coverage before: 61.43%
- Coverage after: 88.95%
- New rows recovered: 448,286
- Missing after reconstruction: 179,996

Recovered rows are saved to `data/processed/passport_strength_demig_recovered_rows.csv`.

### Remaining Missing After Reconstruction

country_of_origin  aliyah_year  count
           בריה"מ         1994  66639
           בריה"מ         1993  65144
           בריה"מ         1995  37902
           רומניה         1990   1434
           רומניה         1991    515
           רומניה         1994    496
           רומניה         1992    463
           רומניה         1993    389
           בריה"מ         1996    362
           רומניה         1995    353
           רומניה         1996    345
           רומניה         1997    323
           רומניה         1999    294
           רומניה         2000    279
        יוגוסלביה         1994    262
           רומניה         1998    212
           רומניה         2001    204
          ונצואלה         2018    171
           בריה"מ         1997    168
        יוגוסלביה         1999    166

## Decision

Can Passport Strength reach acceptable coverage for full-population thesis use?

**NO.**

With source-backed DEMIG reconstruction, coverage reaches 88.95%. That is much better than the current 61.43%, and the 1990-1992 Former USSR rows are recoverable from DEMIG using direct historical nationality code `USR`, not successor-state or GDP-based imputation.

However, 179,996 rows remain missing. The remaining uncovered population is systematic, not random: it is dominated by USSR-labeled 1993-1995 records after valid broad DEMIG coverage for `USR` ends, plus smaller uncovered country-year pockets. Under the current rule set, these cannot be repaired without successor-state assumptions, GDP-based inference, or another source. Passport Strength is therefore not acceptable as a full-population core thesis feature yet. It can be used only as a filtered/supplementary mobility-context feature with explicit denominator disclosure, or after an additional source-backed repair of the remaining historical country-years.
