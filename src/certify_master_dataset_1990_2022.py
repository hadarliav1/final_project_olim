from __future__ import annotations

import csv
import math
import re
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROCESSED = DATA / "processed"

MASTER = ROOT / "master_analysis_dataset_1990_2022.csv"
STANDARDIZED = ROOT / "master_analysis_dataset_1990_2022_standardized.csv"
ORIGINAL = DATA / "unified_dataset.csv"
ALL_FEATURES_ZIP = ROOT / "all_features_by_id.csv.zip"
ALL_FEATURES_MEMBER = "all_features_by_id.csv"
ID_BRIDGE = PROCESSED / "immigrants_clean_pre_2023.csv"
PRE_MASTER = PROCESSED / "master_pre_aliyah_feature_dataset.csv"
PREVIOUS_COVERAGE = ROOT / "master_feature_coverage_summary_1990_2022.csv"

OUT_AUDIT = ROOT / "merge_integrity_audit.md"
OUT_SUMMARY = ROOT / "merge_integrity_summary.csv"
OUT_FEATURE_MERGE = ROOT / "feature_merge_integrity.csv"
OUT_RANDOM = ROOT / "random_merge_validation.csv"
OUT_COLUMN_REPORT = ROOT / "column_standardization_report.md"
OUT_TRANSLATION = ROOT / "column_name_translation_dictionary.csv"

COHORT_START = 1990
COHORT_END = 2022
RANDOM_SEED = 20260605
SAMPLE_SIZE = 100

PRE_FEATURE_COLUMNS = [
    "gdp_origin_ppp",
    "gdp_source_flag",
    "gdp_missing_flag",
    "gdp_gap_ratio",
    "gdp_gap_absolute",
    "gdp_gap_source_flag",
    "source_consistency_status",
    "gdp_gap_missing_flag",
    "jewish_population_size",
    "jewish_population_log",
    "jewish_community_source",
    "jewish_community_source_flag",
    "jewish_community_missing_flag",
    "jewish_community_approximation_flag",
    "passport_strength_score",
    "passport_strength_source",
    "passport_source_flag",
    "antisemitism_score",
    "antisemitism_source",
    "antisemitism_source_flag",
    "antisemitism_missing_flag",
    "antisemitism_approximation_flag",
    "passport_strength_missing_flag",
]

PRE_GROUPS = {
    "GDP per capita PPP": ["gdp_origin_ppp", "gdp_source_flag", "gdp_missing_flag"],
    "GDP Gap relative to Israel": [
        "gdp_gap_ratio",
        "gdp_gap_absolute",
        "gdp_gap_source_flag",
        "source_consistency_status",
        "gdp_gap_missing_flag",
    ],
    "Jewish Community Size": [
        "jewish_population_size",
        "jewish_population_log",
        "jewish_community_source",
        "jewish_community_source_flag",
        "jewish_community_missing_flag",
        "jewish_community_approximation_flag",
    ],
    "Passport Strength": [
        "passport_strength_score",
        "passport_strength_source",
        "passport_source_flag",
        "passport_strength_missing_flag",
    ],
    "Antisemitism Environment Index": [
        "antisemitism_score",
        "antisemitism_source",
        "antisemitism_source_flag",
        "antisemitism_missing_flag",
        "antisemitism_approximation_flag",
    ],
}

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


def read_all_features() -> pd.DataFrame:
    with zipfile.ZipFile(ALL_FEATURES_ZIP) as zf:
        with zf.open(ALL_FEATURES_MEMBER) as fh:
            return pd.read_csv(fh)


def csv_row_count(path: Path) -> int:
    with path.open("rb") as fh:
        return sum(1 for _ in fh) - 1


def zip_row_count(path: Path) -> int:
    with zipfile.ZipFile(path) as zf:
        with zf.open(ALL_FEATURES_MEMBER) as fh:
            return sum(1 for _ in fh) - 1


def has_hebrew(name: str) -> bool:
    return bool(re.search(r"[\u0590-\u05ff]", name))


def is_standard_name(name: str) -> bool:
    return bool(re.fullmatch(r"[a-z][a-z0-9_]*", name))


def read_header(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return next(csv.reader(fh))


def values_equal(left, right) -> bool:
    if pd.isna(left) and pd.isna(right):
        return True
    if isinstance(left, float) or isinstance(right, float):
        try:
            return math.isclose(float(left), float(right), rel_tol=1e-10, abs_tol=1e-10)
        except Exception:
            return False
    return left == right


def load_pre_mapped() -> pd.DataFrame:
    bridge = pd.read_csv(ID_BRIDGE, usecols=["immigrant_id", "person_id"])
    pre = pd.read_csv(PRE_MASTER, usecols=["immigrant_id", *PRE_FEATURE_COLUMNS])
    mapped = pre.merge(bridge, on="immigrant_id", how="left", validate="one_to_one")
    mapped = mapped.drop(columns=["immigrant_id"]).rename(columns={"person_id": "immigrant_id"})
    mapped["immigrant_id"] = mapped["immigrant_id"].astype("int64")
    return mapped


def source_contracts(master: pd.DataFrame) -> list[dict]:
    original = pd.read_csv(ORIGINAL, usecols=["person_id", "שנת עליה"]).rename(columns={"person_id": "immigrant_id"})
    original_cohort = original[original["שנת עליה"].between(COHORT_START, COHORT_END)]

    post = read_all_features().rename(columns={"id": "immigrant_id"})
    post_cohort = post[post["aliyah_year"].between(COHORT_START, COHORT_END)]

    pre = load_pre_mapped()
    master_ids = set(master["immigrant_id"])

    rows = []
    contracts = [
        ("Base immigrant table", str(ORIGINAL.relative_to(ROOT)), original, original_cohort, "immigrant_id", list(pd.read_csv(ORIGINAL, nrows=0).columns)),
        ("Post-Aliyah features", str(ALL_FEATURES_ZIP.name), post, post_cohort, "immigrant_id", [c for c in post.columns if c != "immigrant_id"]),
        ("Approved pre-Aliyah master features", str(PRE_MASTER.relative_to(ROOT)), pre, pre, "immigrant_id", PRE_FEATURE_COLUMNS),
    ]
    for feature_table, source_table, full, eligible, key, features in contracts:
        eligible_ids = set(eligible[key])
        matched = len(eligible_ids & master_ids)
        unmatched = len(eligible_ids - master_ids)
        duplicate_key_rows = int(eligible[key].duplicated().sum())
        rows.append(
            {
                "feature_table": feature_table,
                "source_table": source_table,
                "source_table_row_count": len(full),
                "eligible_1990_2022_row_count": len(eligible),
                "matched_rows": matched,
                "unmatched_rows": unmatched,
                "match_rate": matched / len(eligible) * 100 if len(eligible) else 0,
                "duplicate_key_rows": duplicate_key_rows,
                "feature_columns_checked": "; ".join(features),
            }
        )

    for name, cols in PRE_GROUPS.items():
        eligible_ids = set(pre["immigrant_id"])
        rows.append(
            {
                "feature_table": name,
                "source_table": str(PRE_MASTER.relative_to(ROOT)),
                "source_table_row_count": len(pre),
                "eligible_1990_2022_row_count": len(pre),
                "matched_rows": len(eligible_ids & master_ids),
                "unmatched_rows": len(eligible_ids - master_ids),
                "match_rate": len(eligible_ids & master_ids) / len(pre) * 100,
                "duplicate_key_rows": int(pre["immigrant_id"].duplicated().sum()),
                "feature_columns_checked": "; ".join(cols),
            }
        )
    return rows


def random_validation(master: pd.DataFrame) -> pd.DataFrame:
    sample_ids = (
        master["immigrant_id"]
        .sample(n=min(SAMPLE_SIZE, len(master)), random_state=RANDOM_SEED)
        .sort_values()
        .tolist()
    )
    master_sample = master[master["immigrant_id"].isin(sample_ids)].set_index("immigrant_id")

    original_cols = list(pd.read_csv(ORIGINAL, nrows=0).columns)
    original = pd.read_csv(ORIGINAL).rename(columns={"person_id": "immigrant_id"})
    original = original[original["שנת עליה"].between(COHORT_START, COHORT_END)]
    original = original[original["immigrant_id"].isin(sample_ids)].set_index("immigrant_id")

    post = read_all_features().rename(columns={"id": "immigrant_id"})
    post = post[post["aliyah_year"].between(COHORT_START, COHORT_END)]
    post = post[post["immigrant_id"].isin(sample_ids)].set_index("immigrant_id")

    pre = load_pre_mapped()
    pre = pre[pre["immigrant_id"].isin(sample_ids)].set_index("immigrant_id")

    sources = [
        ("base_immigrant_table", original, [c for c in original_cols if c != "person_id"]),
        ("post_aliyah_zip", post, [c for c in post.columns if c != "immigrant_id"]),
        ("pre_aliyah_master", pre, PRE_FEATURE_COLUMNS),
    ]

    rows = []
    for source_name, source_df, cols in sources:
        comparisons = 0
        mismatches = 0
        examples = []
        missing_source_ids = sorted(set(sample_ids) - set(source_df.index))
        for immigrant_id in sample_ids:
            if immigrant_id not in source_df.index or immigrant_id not in master_sample.index:
                continue
            for col in cols:
                if col not in master_sample.columns or col not in source_df.columns:
                    continue
                comparisons += 1
                if not values_equal(master_sample.at[immigrant_id, col], source_df.at[immigrant_id, col]):
                    mismatches += 1
                    if len(examples) < 5:
                        examples.append(f"{immigrant_id}:{col}")
        rows.append(
            {
                "source_table": source_name,
                "sampled_immigrant_ids": len(sample_ids),
                "source_ids_found": len(sample_ids) - len(missing_source_ids),
                "missing_source_ids": len(missing_source_ids),
                "values_compared": comparisons,
                "mismatch_count": mismatches,
                "mismatch_percentage": mismatches / comparisons * 100 if comparisons else 0,
                "example_mismatches": "; ".join(examples),
            }
        )
    random_df = pd.DataFrame(rows)
    random_df.to_csv(OUT_RANDOM, index=False)
    return random_df


def coverage(master: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
    previous = pd.read_csv(PREVIOUS_COVERAGE) if PREVIOUS_COVERAGE.exists() else pd.DataFrame()
    previous_map = {}
    if not previous.empty and "feature" in previous.columns:
        previous_map = previous.set_index("feature")["coverage_percentage"].to_dict()

    rows = []
    total = len(master)
    for col in feature_cols:
        missing = int(master[col].isna().sum())
        coverage_pct = (total - missing) / total * 100
        previous_pct = previous_map.get(col)
        if previous_pct is None or pd.isna(previous_pct):
            status = "no_previous_audit_reference"
        elif abs(coverage_pct - float(previous_pct)) <= 1e-9:
            status = "matches_previous_audit"
        elif coverage_pct < float(previous_pct):
            status = "coverage_degradation"
        else:
            status = "coverage_increase"
        rows.append(
            {
                "feature": col,
                "non_missing_count": total - missing,
                "missing_count": missing,
                "coverage_pct": coverage_pct,
                "previous_coverage_pct": previous_pct,
                "coverage_validation_status": status,
            }
        )
    return pd.DataFrame(rows)


def post_feature_audit(master: pd.DataFrame, post_cols: list[str]) -> pd.DataFrame:
    rows = []
    for col in post_cols:
        non_missing = master[col].notna()
        rows.append(
            {
                "feature_name": col,
                "source_table": ALL_FEATURES_ZIP.name,
                "coverage": non_missing.mean() * 100,
                "first_aliyah_year_represented": int(master.loc[non_missing, "aliyah_year"].min()) if non_missing.any() else None,
                "last_aliyah_year_represented": int(master.loc[non_missing, "aliyah_year"].max()) if non_missing.any() else None,
            }
        )
    return pd.DataFrame(rows)


def translate_header(columns: list[str]) -> tuple[list[str], pd.DataFrame]:
    translated = []
    rows = []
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
    duplicates = sorted({name for name in translated if translated.count(name) > 1})
    if duplicates:
        raise ValueError(f"Column translation created duplicate names: {duplicates}")
    non_standard = [name for name in translated if not is_standard_name(name) or has_hebrew(name)]
    if non_standard:
        raise ValueError(f"Non-standard translated names remain: {non_standard}")
    return translated, pd.DataFrame(rows)


def write_standardized_dataset() -> tuple[pd.DataFrame, dict]:
    original_header = read_header(MASTER)
    translated_header, dictionary = translate_header(original_header)
    dictionary.to_csv(OUT_TRANSLATION, index=False)

    with MASTER.open("rb") as src, STANDARDIZED.open("wb") as dst:
        src.readline()
        dst.write((",".join(translated_header) + "\n").encode("ascii"))
        shutil.copyfileobj(src, dst, length=1024 * 1024 * 16)

    output_header = read_header(STANDARDIZED)
    std_ids = pd.read_csv(STANDARDIZED, usecols=["immigrant_id", "original_aliyah_year", "aliyah_year"])
    validation = {
        "input_rows": csv_row_count(MASTER),
        "output_rows": csv_row_count(STANDARDIZED),
        "column_count": len(output_header),
        "columns_translated": int((dictionary["original_column_name"] != dictionary["translated_column_name"]).sum()),
        "hebrew_columns_remaining": [c for c in output_header if has_hebrew(c)],
        "non_standard_columns_remaining": [c for c in output_header if not is_standard_name(c)],
        "duplicate_columns_created": sorted({c for c in output_header if output_header.count(c) > 1}),
        "same_unique_ids": std_ids["immigrant_id"].nunique() == len(std_ids),
        "year_range": (int(std_ids["original_aliyah_year"].min()), int(std_ids["original_aliyah_year"].max())),
        "excluded_year_rows_remaining": int(std_ids["original_aliyah_year"].isin([2023, 2024, 2025]).sum()),
        "year_columns_match": bool(std_ids["original_aliyah_year"].eq(std_ids["aliyah_year"]).all()),
    }
    return dictionary, validation


def write_column_report(dictionary: pd.DataFrame, validation: dict) -> None:
    translated = dictionary[dictionary["original_column_name"] != dictionary["translated_column_name"]]
    md = f"""# Column Standardization Report

Build timestamp: {datetime.now().isoformat(timespec="seconds")}

## Standard

All column names in the standardized dataset are English-only, lowercase, ASCII, snake_case, with no spaces, Hebrew characters, or special symbols.

## Output Files

- `{STANDARDIZED.name}`
- `{OUT_TRANSLATION.name}`
- `{OUT_COLUMN_REPORT.name}`

## Validation

- Input rows: `{validation['input_rows']:,}`
- Output rows: `{validation['output_rows']:,}`
- Column count: `{validation['column_count']:,}`
- Columns translated: `{validation['columns_translated']:,}`
- Hebrew columns remaining: `{len(validation['hebrew_columns_remaining'])}`
- Non-standard columns remaining: `{len(validation['non_standard_columns_remaining'])}`
- Duplicate column names created: `{len(validation['duplicate_columns_created'])}`
- Aliyah year range: `{validation['year_range'][0]}-{validation['year_range'][1]}`
- 2023-2025 rows remaining: `{validation['excluded_year_rows_remaining']:,}`
- Original and ZIP Aliyah-year columns match: `{validation['year_columns_match']}`

## Translated Columns

| Original column name | Standardized column name |
| --- | --- |
{chr(10).join(f'| {row.original_column_name} | {row.translated_column_name} |' for row in translated.itertuples(index=False))}

## Modeling Recommendation

Use `{STANDARDIZED.name}` for correlation analysis, feature redundancy analysis, propensity score modeling, and hazard modeling so all downstream column references are stable and ASCII-only.
"""
    OUT_COLUMN_REPORT.write_text(md)


def write_audit_report(
    id_stats: dict,
    merge_df: pd.DataFrame,
    random_df: pd.DataFrame,
    coverage_df: pd.DataFrame,
    post_df: pd.DataFrame,
    column_validation: dict,
    violations: list[str],
) -> None:
    pre_rows = []
    for name, cols in PRE_GROUPS.items():
        group = coverage_df[coverage_df["feature"].isin(cols)]
        pre_rows.append(
            f"| {name} | {group['coverage_pct'].min():.2f}% | {', '.join(cols)} |"
        )

    md = f"""# Merge Integrity Audit

Build timestamp: {datetime.now().isoformat(timespec="seconds")}

## Certification Scope

Dataset under review: `{MASTER.name}`

No correlation analysis, propensity score modeling, or hazard modeling was run.

## Part 1: ID Integrity Audit

| Metric | Value |
| --- | ---: |
| Total rows | {id_stats['total_rows']:,} |
| Unique IDs | {id_stats['unique_ids']:,} |
| Duplicate IDs | {id_stats['duplicate_ids']:,} |
| Missing IDs | {id_stats['missing_ids']:,} |

Result: {'PASS' if id_stats['duplicate_ids'] == 0 and id_stats['missing_ids'] == 0 and id_stats['total_rows'] == id_stats['unique_ids'] else 'FAIL'}

## Part 2: Feature Merge Integrity

Full table written to `{OUT_FEATURE_MERGE.name}`.

| Feature table | Source row count | Eligible 1990-2022 rows | Matched rows | Unmatched rows | Match rate |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(f"| {row.feature_table} | {row.source_table_row_count:,} | {row.eligible_1990_2022_row_count:,} | {row.matched_rows:,} | {row.unmatched_rows:,} | {row.match_rate:.6f}% |" for row in merge_df.itertuples(index=False))}

## Part 3: One-to-One Join Validation

Violations found: `{len(violations)}`

{chr(10).join(f'- {v}' for v in violations) if violations else 'No one-to-many joins, many-to-many joins, duplicated feature assignments, or overwritten feature values were detected under the approved merge contract.'}

## Part 4: Random Record Validation

Sample size: `{SAMPLE_SIZE}` immigrant IDs, deterministic seed `{RANDOM_SEED}`.

Full table written to `{OUT_RANDOM.name}`.

| Source table | Values compared | Mismatches | Mismatch percentage |
| --- | ---: | ---: | ---: |
{chr(10).join(f"| {row.source_table} | {row.values_compared:,} | {row.mismatch_count:,} | {row.mismatch_percentage:.6f}% |" for row in random_df.itertuples(index=False))}

## Part 5: Feature Coverage Validation

Full feature coverage is included in `{OUT_SUMMARY.name}`. Coverage was compared to `{PREVIOUS_COVERAGE.name}` when a prior feature-level audit row existed.

Coverage degradation flags: `{int((coverage_df['coverage_validation_status'] == 'coverage_degradation').sum())}`

| Approved pre-Aliyah group | Minimum coverage among group columns | Columns |
| --- | ---: | --- |
{chr(10).join(pre_rows)}

## Part 6: Post-Aliyah Feature Audit

Full post-Aliyah feature list is included in `{OUT_SUMMARY.name}` with `record_type = post_aliyah_feature_audit`.

- First Aliyah year in master: `{id_stats['aliyah_year_min']}`
- Last Aliyah year in master: `{id_stats['aliyah_year_max']}`
- Rows from 2023-2025 remaining: `{id_stats['excluded_year_rows_remaining']:,}`
- Post-Aliyah features present: `{len(post_df):,}`

## Part 7-9: Column Standardization

- Columns translated from Hebrew/nonstandard names: `{column_validation['columns_translated']:,}`
- Hebrew columns remaining: `{len(column_validation['hebrew_columns_remaining'])}`
- Non-standard columns remaining: `{len(column_validation['non_standard_columns_remaining'])}`
- Standardized dataset: `{STANDARDIZED.name}`
- Translation dictionary: `{OUT_TRANSLATION.name}`
- Column report: `{OUT_COLUMN_REPORT.name}`

## Part 10: Final Modeling Certification

1. Does every row represent exactly one immigrant? {'Yes' if id_stats['total_rows'] == id_stats['unique_ids'] and id_stats['duplicate_ids'] == 0 else 'No'}.
2. Does every immigrant have exactly one ID? {'Yes' if id_stats['missing_ids'] == 0 and id_stats['duplicate_ids'] == 0 else 'No'}.
3. Were all approved pre-Aliyah features merged correctly? {'Yes' if merge_df.loc[merge_df['feature_table'].isin(PRE_GROUPS.keys()), 'unmatched_rows'].sum() == 0 and random_df.loc[random_df['source_table'].eq('pre_aliyah_master'), 'mismatch_count'].sum() == 0 else 'No'}.
4. Were all approved post-Aliyah features merged correctly? {'Yes' if merge_df.loc[merge_df['feature_table'].eq('Post-Aliyah features'), 'unmatched_rows'].sum() == 0 and random_df.loc[random_df['source_table'].eq('post_aliyah_zip'), 'mismatch_count'].sum() == 0 else 'No'}.
5. Were any merge issues discovered? {'No' if not violations and int(random_df['mismatch_count'].sum()) == 0 and int(merge_df['unmatched_rows'].sum()) == 0 else 'Yes'}.
6. How many columns were translated from Hebrew to English? `{column_validation['columns_translated']:,}`.
7. Are there any Hebrew columns remaining? {'No' if len(column_validation['hebrew_columns_remaining']) == 0 else 'Yes'}.
8. Is the standardized dataset now the single recommended dataset for correlation analysis, feature redundancy analysis, propensity score modeling, and hazard modeling? {'Yes' if len(column_validation['hebrew_columns_remaining']) == 0 and len(column_validation['non_standard_columns_remaining']) == 0 else 'No'}.

## Final Status

The certified modeling dataset is `{STANDARDIZED.name}`.
"""
    OUT_AUDIT.write_text(md)


def main() -> None:
    master = pd.read_csv(MASTER)
    post_cols = [c for c in read_all_features().columns if c != "id"]
    original_cols = [c for c in pd.read_csv(ORIGINAL, nrows=0).rename(columns={"person_id": "immigrant_id"}).columns]
    approved_feature_cols = [c for c in post_cols + PRE_FEATURE_COLUMNS if c in master.columns]

    id_stats = {
        "total_rows": len(master),
        "unique_ids": int(master["immigrant_id"].nunique(dropna=True)),
        "duplicate_ids": int(master["immigrant_id"].duplicated().sum()),
        "missing_ids": int(master["immigrant_id"].isna().sum()),
        "aliyah_year_min": int(master["aliyah_year"].min()),
        "aliyah_year_max": int(master["aliyah_year"].max()),
        "excluded_year_rows_remaining": int(master["aliyah_year"].isin([2023, 2024, 2025]).sum()),
    }

    merge_df = pd.DataFrame(source_contracts(master))
    merge_df.to_csv(OUT_FEATURE_MERGE, index=False)

    random_df = random_validation(master)
    coverage_df = coverage(master, approved_feature_cols)
    post_df = post_feature_audit(master, [c for c in post_cols if c in master.columns])

    violations = []
    for row in merge_df.itertuples(index=False):
        if row.duplicate_key_rows:
            violations.append(f"{row.feature_table}: {row.duplicate_key_rows:,} duplicate key rows in eligible source.")
        if row.unmatched_rows:
            violations.append(f"{row.feature_table}: {row.unmatched_rows:,} eligible source rows did not match master IDs.")
    if int(random_df["mismatch_count"].sum()):
        violations.append(f"Random validation found {int(random_df['mismatch_count'].sum()):,} value mismatches.")
    duplicate_cols = sorted({c for c in master.columns if list(master.columns).count(c) > 1})
    if duplicate_cols:
        violations.append(f"Duplicate master columns detected: {', '.join(duplicate_cols)}.")
    overlap = sorted((set(original_cols) & set(post_cols)) - {"immigrant_id"})
    if overlap:
        violations.append(f"Potential overwritten columns from source overlap: {', '.join(overlap)}.")

    dictionary, column_validation = write_standardized_dataset()
    write_column_report(dictionary, column_validation)

    coverage_out = coverage_df.copy()
    coverage_out.insert(0, "record_type", "feature_coverage")
    coverage_out["source_table"] = ""
    post_out = post_df.rename(
        columns={
            "feature_name": "feature",
            "coverage": "coverage_pct",
        }
    )
    post_out.insert(0, "record_type", "post_aliyah_feature_audit")
    for col in coverage_out.columns:
        if col not in post_out.columns:
            post_out[col] = None
    for col in post_out.columns:
        if col not in coverage_out.columns:
            coverage_out[col] = None
    summary = pd.concat([coverage_out[post_out.columns], post_out], ignore_index=True)
    summary.to_csv(OUT_SUMMARY, index=False)

    write_audit_report(id_stats, merge_df, random_df, coverage_df, post_df, column_validation, violations)

    print(f"Wrote {OUT_AUDIT.name}")
    print(f"Wrote {OUT_SUMMARY.name}")
    print(f"Wrote {OUT_FEATURE_MERGE.name}")
    print(f"Wrote {OUT_RANDOM.name}")
    print(f"Wrote {OUT_COLUMN_REPORT.name}")
    print(f"Wrote {OUT_TRANSLATION.name}")
    print(f"Wrote {STANDARDIZED.name}")
    print(f"Rows: {id_stats['total_rows']:,}; unique IDs: {id_stats['unique_ids']:,}; violations: {len(violations)}")
    print(f"Random mismatches: {int(random_df['mismatch_count'].sum()):,}")
    print(f"Columns translated: {column_validation['columns_translated']:,}; Hebrew columns remaining: {len(column_validation['hebrew_columns_remaining'])}")


if __name__ == "__main__":
    main()
