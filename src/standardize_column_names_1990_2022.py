from __future__ import annotations

import csv
import re
import shutil
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "master_analysis_dataset_1990_2022.csv"
OUTPUT = ROOT / "master_analysis_dataset_1990_2022_standardized.csv"
DICTIONARY = ROOT / "column_name_translation_dictionary.csv"
REPORT = ROOT / "column_standardization_report.md"


HEBREW_TRANSLATIONS = {
    "שנת עליה": ("original_aliyah_year", "Original Hebrew Aliyah year column from the base immigrant dataset; named original_ to avoid collision with ZIP-derived aliyah_year."),
    "שנת לידה": ("birth_year", "Birth year from the original immigrant dataset."),
    "מגדר": ("gender", "Gender from the original immigrant dataset."),
    "סוג משפחה": ("family_type", "Family type from the original immigrant dataset."),
    "קוד ארץ מוצא": ("origin_country_code", "Origin-country code from the original immigrant dataset."),
    "ארץ מוצא": ("origin_country", "Origin country name from the original immigrant dataset."),
    "קוד מקצוע": ("profession_code", "Profession code from the original immigrant dataset."),
    "מקצוע ממערכת עולים": ("profession_description", "Profession description from the immigrant/olim source system."),
    "קורסים ללא ואוצרים": ("used_courses_without_vouchers_original", "Original service-use flag for courses without vouchers; named original to distinguish from standardized ZIP service flag."),
    "שנת סיוע קורסים ללא ואוצרים": ("courses_without_vouchers_assistance_year", "Assistance year for the original courses-without-vouchers service field."),
    "קוד קורס ללא ואוצ'ר": ("course_without_voucher_code", "Course code for the original courses-without-voucher service field."),
    "תיאור קורס ללא ואוצ'ר": ("course_without_voucher_description", "Course description for the original courses-without-voucher service field."),
    "קידום העסקה": ("used_employment_promotion_original", "Original service-use flag for employment promotion; named original to distinguish from standardized ZIP service flag."),
    "קידום העסקה שנת ביצוע אחרון": ("employment_promotion_last_year", "Last execution year for the original employment-promotion service field."),
    "פניה למרכז תעסוקה": ("used_employment_center_referral_original", "Original service-use flag for employment-center referral; named original to distinguish from standardized ZIP service flag."),
    "שנת סיוע מקסימלית במרכז תעסוקה": ("employment_center_latest_assistance_year", "Latest assistance year for employment-center support."),
    "בקשה לואוצר": ("used_voucher_request_original", "Original service-use flag for voucher request; named original to distinguish from standardized ZIP service flag."),
    "שנה אחרונה של בקשה לואוצר": ("voucher_request_last_year", "Last year of voucher-request activity."),
    "קוד קורס": ("voucher_course_code", "Course code associated with the voucher course/request field."),
    "תיאור קורס": ("voucher_course_description", "Course description associated with the voucher course/request field."),
    "סיוע משלים לקורסים": ("used_supplementary_courses_aid_original", "Original service-use flag for supplementary courses aid; named original to distinguish from standardized ZIP service flag."),
    "שנת סיוע משלים לקורסים": ("supplementary_courses_aid_year", "Assistance year for supplementary courses aid."),
    "הבטחת הכנסה": ("used_income_guarantee_original", "Original service-use flag for income guarantee; named original to distinguish from standardized ZIP service flag."),
    "שנת סיוע הבטחת הכנסה": ("income_guarantee_assistance_year", "Assistance year for income guarantee."),
    "סיוע לאומן": ("used_artist_aid_original", "Original service-use flag for artist aid; named original to distinguish from standardized ZIP service flag."),
    "שנת ביצוע מקסימלית לסיוע לאומן": ("artist_aid_latest_execution_year", "Latest execution year for artist aid."),
    "עברית מתקדמת": ("used_advanced_hebrew_original", "Original service-use flag for advanced Hebrew; named original to distinguish from standardized ZIP service flag."),
    "עברית מתקדמת שנת ביצוע": ("advanced_hebrew_execution_year", "Execution year for advanced Hebrew support."),
    "קיום בקשה ליזמות": ("used_entrepreneurship_request_original", "Original service-use flag for entrepreneurship request; named original to distinguish from standardized ZIP service flag."),
    "שנת בקשה אחרון ביזמות": ("entrepreneurship_request_last_year", "Last request year for entrepreneurship support."),
    "מנהל הסטודנטים": ("used_student_authority_original", "Original service-use flag for Student Authority support; named original to distinguish from standardized ZIP service flag."),
    "שנת סיוע אחרונה מנהל הסטודנטים": ("student_authority_last_assistance_year", "Last assistance year for Student Authority support."),
    "האם עזב?": ("left_israel_original", "Original departure indicator from the base immigrant dataset; named original to distinguish from leave-year features."),
    "שנת עזיבה": ("original_leave_year", "Original Hebrew leave year column from the base immigrant dataset; named original to avoid collision with ZIP-derived leave_year."),
}


def is_standard_name(name: str) -> bool:
    return bool(re.fullmatch(r"[a-z][a-z0-9_]*", name))


def has_hebrew(name: str) -> bool:
    return bool(re.search(r"[\u0590-\u05ff]", name))


def read_header(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return next(csv.reader(fh))


def translate_header(columns: list[str]) -> tuple[list[str], pd.DataFrame]:
    rows = []
    translated = []
    for col in columns:
        if col in HEBREW_TRANSLATIONS:
            new_col, explanation = HEBREW_TRANSLATIONS[col]
        elif is_standard_name(col) and not has_hebrew(col):
            new_col = col
            explanation = "Already English lowercase snake_case ASCII; unchanged."
        else:
            new_col = re.sub(r"[^a-z0-9]+", "_", col.lower()).strip("_")
            explanation = "Mechanically standardized to lowercase ASCII snake_case."
        translated.append(new_col)
        rows.append(
            {
                "original_column_name": col,
                "translated_column_name": new_col,
                "translation_explanation": explanation,
            }
        )

    duplicate_names = sorted({name for name in translated if translated.count(name) > 1})
    if duplicate_names:
        raise ValueError(f"Column translation created duplicate names: {duplicate_names}")

    non_standard = [name for name in translated if not is_standard_name(name) or has_hebrew(name)]
    if non_standard:
        raise ValueError(f"Non-standard translated column names remain: {non_standard}")

    return translated, pd.DataFrame(rows)


def write_header_only_renamed_csv(input_path: Path, output_path: Path, translated_header: list[str]) -> None:
    with input_path.open("rb") as src, output_path.open("wb") as dst:
        src.readline()
        header = ",".join(translated_header).encode("ascii") + b"\n"
        dst.write(header)
        shutil.copyfileobj(src, dst, length=1024 * 1024 * 16)


def count_data_rows(path: Path) -> int:
    with path.open("rb") as fh:
        return sum(1 for _ in fh) - 1


def main() -> None:
    original_header = read_header(INPUT)
    translated_header, dictionary = translate_header(original_header)

    dictionary.to_csv(DICTIONARY, index=False)
    write_header_only_renamed_csv(INPUT, OUTPUT, translated_header)

    output_header = read_header(OUTPUT)
    if output_header != translated_header:
        raise ValueError("Standardized output header does not match translation dictionary.")

    input_rows = count_data_rows(INPUT)
    output_rows = count_data_rows(OUTPUT)
    if input_rows != output_rows:
        raise ValueError(f"Row-count mismatch after header rename: {input_rows:,} vs {output_rows:,}.")

    ids = pd.read_csv(OUTPUT, usecols=["immigrant_id", "original_aliyah_year", "aliyah_year"])
    validation = {
        "input_rows": input_rows,
        "output_rows": output_rows,
        "column_count": len(translated_header),
        "translated_columns": int((dictionary["original_column_name"] != dictionary["translated_column_name"]).sum()),
        "unchanged_columns": int((dictionary["original_column_name"] == dictionary["translated_column_name"]).sum()),
        "unique_immigrant_ids": int(ids["immigrant_id"].nunique()),
        "duplicate_immigrant_ids": int(len(ids) - ids["immigrant_id"].nunique()),
        "aliyah_year_min": int(ids["original_aliyah_year"].min()),
        "aliyah_year_max": int(ids["original_aliyah_year"].max()),
        "excluded_year_rows_remaining": int(ids["original_aliyah_year"].isin([2023, 2024, 2025]).sum()),
        "year_columns_match": bool(ids["original_aliyah_year"].eq(ids["aliyah_year"]).all()),
        "hebrew_columns_remaining": [c for c in output_header if has_hebrew(c)],
        "non_standard_columns_remaining": [c for c in output_header if not is_standard_name(c)],
        "duplicate_columns_created": sorted({c for c in output_header if output_header.count(c) > 1}),
    }

    unchanged = dictionary.loc[
        dictionary["original_column_name"].eq(dictionary["translated_column_name"]),
        "translated_column_name",
    ].tolist()
    translated_rows = dictionary.loc[
        ~dictionary["original_column_name"].eq(dictionary["translated_column_name"])
    ]

    md = f"""# Column Standardization Report

Build timestamp: {datetime.now().isoformat(timespec="seconds")}

## Standard

All column names in the standardized dataset are English-only, lowercase, ASCII, snake_case, with no spaces, Hebrew characters, or special symbols.

## Output Files

- `{OUTPUT.name}`
- `{DICTIONARY.name}`
- `{REPORT.name}`

## Validation

- Input rows: `{validation['input_rows']:,}`
- Output rows: `{validation['output_rows']:,}`
- Column count: `{validation['column_count']:,}`
- Unique immigrant IDs: `{validation['unique_immigrant_ids']:,}`
- Duplicate immigrant IDs: `{validation['duplicate_immigrant_ids']:,}`
- Aliyah year range: `{validation['aliyah_year_min']}-{validation['aliyah_year_max']}`
- 2023-2025 rows remaining: `{validation['excluded_year_rows_remaining']:,}`
- Hebrew columns remaining: `{len(validation['hebrew_columns_remaining'])}`
- Non-standard columns remaining: `{len(validation['non_standard_columns_remaining'])}`
- Duplicate column names created: `{len(validation['duplicate_columns_created'])}`
- Original and ZIP Aliyah-year columns match: `{validation['year_columns_match']}`

## Translation Summary

- Columns translated: `{validation['translated_columns']:,}`
- Columns unchanged: `{validation['unchanged_columns']:,}`

## Translated Columns

| Original column name | Standardized column name |
| --- | --- |
{chr(10).join(f'| {row.original_column_name} | {row.translated_column_name} |' for row in translated_rows.itertuples(index=False))}

## Columns Remaining Unchanged

{chr(10).join(f'- `{col}`' for col in unchanged)}

## Modeling Recommendation

The standardized dataset is now the recommended dataset for:

- Correlation analysis
- Propensity score modeling
- Hazard modeling

Use `{OUTPUT.name}` for downstream scripts so all column references are stable and ASCII-only.
"""
    REPORT.write_text(md)

    print(f"Wrote {OUTPUT.name}")
    print(f"Wrote {DICTIONARY.name}")
    print(f"Wrote {REPORT.name}")
    print(f"Columns translated: {validation['translated_columns']}")
    print(f"Columns unchanged: {validation['unchanged_columns']}")
    print(f"Hebrew columns remaining: {len(validation['hebrew_columns_remaining'])}")
    print(f"Duplicate columns created: {len(validation['duplicate_columns_created'])}")


if __name__ == "__main__":
    main()
