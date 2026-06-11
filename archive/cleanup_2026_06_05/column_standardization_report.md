# Column Standardization Report

Build timestamp: 2026-06-05T09:16:50

## Standard

All column names in the standardized dataset are English-only, lowercase, ASCII, snake_case, with no spaces, Hebrew characters, or special symbols.

## Output Files

- `master_analysis_dataset_1990_2022_standardized.csv`
- `column_name_translation_dictionary.csv`
- `column_standardization_report.md`

## Validation

- Input rows: `1,628,784`
- Output rows: `1,628,784`
- Column count: `101`
- Columns translated: `34`
- Hebrew columns remaining: `0`
- Non-standard columns remaining: `0`
- Duplicate column names created: `0`
- Aliyah year range: `1990-2022`
- 2023-2025 rows remaining: `0`
- Original and ZIP Aliyah-year columns match: `True`

## Translated Columns

| Original column name | Standardized column name |
| --- | --- |
| שנת עליה | original_aliyah_year |
| שנת לידה | birth_year |
| מגדר | gender |
| סוג משפחה | family_type |
| קוד ארץ מוצא | origin_country_code |
| ארץ מוצא | origin_country |
| קוד מקצוע | profession_code |
| מקצוע ממערכת עולים | profession_description |
| קורסים ללא ואוצרים | used_courses_without_vouchers_original |
| שנת סיוע קורסים ללא ואוצרים | courses_without_vouchers_assistance_year |
| קוד קורס ללא ואוצ'ר | course_without_voucher_code |
| תיאור קורס ללא ואוצ'ר | course_without_voucher_description |
| קידום העסקה | used_employment_promotion_original |
| קידום העסקה שנת ביצוע אחרון | employment_promotion_last_year |
| פניה למרכז תעסוקה | used_employment_center_referral_original |
| שנת סיוע מקסימלית במרכז תעסוקה | employment_center_latest_assistance_year |
| בקשה לואוצר | used_voucher_request_original |
| שנה אחרונה של בקשה לואוצר | voucher_request_last_year |
| קוד קורס | voucher_course_code |
| תיאור קורס | voucher_course_description |
| סיוע משלים לקורסים | used_supplementary_courses_aid_original |
| שנת סיוע משלים לקורסים | supplementary_courses_aid_year |
| הבטחת הכנסה | used_income_guarantee_original |
| שנת סיוע הבטחת הכנסה | income_guarantee_assistance_year |
| סיוע לאומן | used_artist_aid_original |
| שנת ביצוע מקסימלית לסיוע לאומן | artist_aid_latest_execution_year |
| עברית מתקדמת | used_advanced_hebrew_original |
| עברית מתקדמת שנת ביצוע | advanced_hebrew_execution_year |
| קיום בקשה ליזמות | used_entrepreneurship_request_original |
| שנת בקשה אחרון ביזמות | entrepreneurship_request_last_year |
| מנהל הסטודנטים | used_student_authority_original |
| שנת סיוע אחרונה מנהל הסטודנטים | student_authority_last_assistance_year |
| האם עזב? | left_israel_original |
| שנת עזיבה | original_leave_year |

## Modeling Recommendation

Use `master_analysis_dataset_1990_2022_standardized.csv` for correlation analysis, feature redundancy analysis, propensity score modeling, and hazard modeling so all downstream column references are stable and ASCII-only.
