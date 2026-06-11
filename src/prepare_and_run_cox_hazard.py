from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from lifelines.statistics import proportional_hazard_test
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
MODEL_READY = ROOT / "master_analysis_dataset_1990_2022_model_ready.csv"
STANDARDIZED = ROOT / "master_analysis_dataset_1990_2022_standardized.csv"
NORMALIZED = ROOT / "master_analysis_dataset_1990_2022_standardized_normalized.csv"

HAZARD_READY = ROOT / "master_analysis_dataset_1990_2022_hazard_ready.csv"
PREP_REPORT = ROOT / "hazard_feature_preparation_report.md"
SURVIVAL_VALIDATION = ROOT / "survival_structure_validation.csv"
RESULTS = ROOT / "cox_hazard_main_results.csv"
SUMMARY = ROOT / "cox_hazard_main_summary.md"
DIAGNOSTICS = ROOT / "cox_hazard_diagnostics.md"
INTERPRETATION = ROOT / "hazard_model_interpretation.md"
FIG_DIR = ROOT / "outputs" / "figures" / "hazard_model"

FOREST = FIG_DIR / "cox_hazard_forest_plot.png"
SURVIVAL_CURVE = FIG_DIR / "survival_curve_key_feature.png"
EVENT_SUMMARY = FIG_DIR / "hazard_event_censoring_summary.png"

SERVICE_COLS = [
    "used_voucher_less_courses",
    "used_employment_promotion",
    "used_employment_center_referral",
    "used_voucher_request",
    "used_supplementary_courses_aid",
    "used_income_guarantee",
    "used_artist_aid",
    "used_advanced_hebrew",
    "used_entrepreneurship_request",
    "used_student_authority",
]

BASE_NUMERIC = [
    "age_at_aliyah",
    "implied_employability_score",
    "is_child_at_aliyah",
    "employability_not_applicable_indicator",
    "employability_missing_indicator",
    "gdp_gap_ratio",
    "jewish_population_log",
    "passport_strength_score",
    "passport_strength_missing_indicator",
    "antisemitism_score",
    "inflation_pct_at_aliyah",
    "unemployment_pct_at_aliyah",
]

CATEGORICAL = ["gender", "family_type", "profession_bucket"]
COX_DURATION = "survival_duration_years_2022"
COX_EVENT = "event_observed_2022"

LABELS = {
    "age_at_aliyah": "Age at Aliyah",
    "implied_employability_score": "Employability score",
    "is_child_at_aliyah": "Child at Aliyah",
    "employability_not_applicable_indicator": "Employability N/A child",
    "employability_missing_indicator": "Employability missing adult",
    "gdp_gap_ratio": "GDP gap ratio",
    "jewish_population_log": "Jewish community size",
    "passport_strength_score": "Passport strength",
    "passport_strength_missing_indicator": "Passport missing",
    "antisemitism_score": "Antisemitism index",
    "inflation_pct_at_aliyah": "Inflation at Aliyah",
    "unemployment_pct_at_aliyah": "Unemployment at Aliyah",
    "used_voucher_less_courses": "Non-voucher courses",
    "used_employment_promotion": "Employment promotion",
    "used_employment_center_referral": "Employment center",
    "used_voucher_request": "Voucher request",
    "used_supplementary_courses_aid": "Course aid",
    "used_income_guarantee": "Income guarantee",
    "used_artist_aid": "Artist aid",
    "used_advanced_hebrew": "Advanced Hebrew",
    "used_entrepreneurship_request": "Entrepreneurship",
    "used_student_authority": "Student Authority",
    "gender_נקבה": "Female",
    "family_type_6+ נפשות": "Family type: 6+ persons",
    "family_type_אחר": "Family type: other",
    "family_type_בודד": "Family type: single",
    "family_type_בודד קשיש": "Family type: single elderly",
    "family_type_זוג": "Family type: couple",
    "family_type_זוג קשישים": "Family type: elderly couple",
    "family_type_חד הורי": "Family type: single parent",
    "profession_bucket_1.0": "Profession bucket 1",
    "profession_bucket_2.0": "Profession bucket 2",
    "profession_bucket_3.0": "Profession bucket 3",
    "profession_bucket_4.0": "Profession bucket 4",
    "profession_bucket_5.0": "Profession bucket 5",
    "profession_bucket_6.0": "Profession bucket 6",
    "profession_bucket_7.0": "Profession bucket 7",
    "profession_bucket_8.0": "Profession bucket 8",
    "profession_bucket_9.0": "Profession bucket 9",
    "profession_bucket_Unknown": "Profession bucket unknown",
}

CLEAN_TERMS = {
    "gender_נקבה": "gender_female",
    "family_type_6+ נפשות": "family_type_6_plus_persons",
    "family_type_אחר": "family_type_other",
    "family_type_בודד": "family_type_single",
    "family_type_בודד קשיש": "family_type_single_elderly",
    "family_type_זוג": "family_type_couple",
    "family_type_זוג קשישים": "family_type_elderly_couple",
    "family_type_חד הורי": "family_type_single_parent",
    "profession_bucket_1.0": "profession_bucket_1",
    "profession_bucket_2.0": "profession_bucket_2",
    "profession_bucket_3.0": "profession_bucket_3",
    "profession_bucket_4.0": "profession_bucket_4",
    "profession_bucket_5.0": "profession_bucket_5",
    "profession_bucket_6.0": "profession_bucket_6",
    "profession_bucket_7.0": "profession_bucket_7",
    "profession_bucket_8.0": "profession_bucket_8",
    "profession_bucket_9.0": "profession_bucket_9",
    "profession_bucket_Unknown": "profession_bucket_unknown",
}


def font(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if p and Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def wrap(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def count_rows(path: Path) -> int:
    with path.open("rb") as fh:
        return sum(1 for _ in fh) - 1


def markdown_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = [
        "| " + " | ".join(cols) + " |",
        "| " + " | ".join("---" for _ in cols) + " |",
    ]
    for row in df.itertuples(index=False):
        values = []
        for value in row:
            if isinstance(value, float):
                values.append(f"{value:.6g}")
            else:
                values.append(str(value))
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def clean_term(term: str) -> str:
    return CLEAN_TERMS.get(term, term)


def label_term(term: str) -> str:
    return LABELS.get(term, term)


def load_and_prepare() -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(MODEL_READY, low_memory=False)
    ids_age = pd.read_csv(STANDARDIZED, usecols=["immigrant_id", "age_at_aliyah"], low_memory=False)
    ids = ids_age["immigrant_id"]
    raw_age = pd.to_numeric(ids_age["age_at_aliyah"], errors="coerce")
    df.insert(0, "immigrant_id", ids)
    df["raw_age_at_aliyah"] = raw_age

    # Remove service typicality meta-features from the main hazard dataset.
    typicality_cols = [c for c in df.columns if "service_typicality" in c or "typicality" in c]
    df = df.drop(columns=typicality_cols, errors="ignore")

    # Passport missingness handling.
    passport_original_missing = df["passport_strength_score"].isna()
    passport_missing_count = int(passport_original_missing.sum())
    passport_missing_pct = passport_original_missing.mean() * 100
    passport_median = float(df.loc[~passport_original_missing, "passport_strength_score"].median())
    passport_departure_present = float(df.loc[~passport_original_missing, "left_israel_original"].mean())
    passport_departure_missing = float(df.loc[passport_original_missing, "left_israel_original"].mean())
    df["passport_strength_missing_indicator"] = passport_original_missing.astype(int)
    df["passport_strength_score"] = df["passport_strength_score"].fillna(passport_median)

    # Employability missingness handling.
    emp_original_missing = df["implied_employability_score"].isna()
    df["is_child_at_aliyah"] = (df["raw_age_at_aliyah"] < 18).astype(int)
    child_missing = emp_original_missing & df["is_child_at_aliyah"].eq(1)
    adult_missing = emp_original_missing & df["is_child_at_aliyah"].eq(0)
    adult_nonmissing = (~emp_original_missing) & df["is_child_at_aliyah"].eq(0)
    adult_emp_median = float(df.loc[adult_nonmissing, "implied_employability_score"].median())
    df["employability_not_applicable_indicator"] = child_missing.astype(int)
    df["employability_missing_indicator"] = adult_missing.astype(int)
    df.loc[child_missing, "implied_employability_score"] = 0.0
    df.loc[adult_missing, "implied_employability_score"] = adult_emp_median

    # Survival structure.
    leave = pd.to_numeric(df["leave_year"], errors="coerce")
    aliyah = pd.to_numeric(df["aliyah_year"], errors="coerce")
    left = pd.to_numeric(df["left_israel_original"], errors="coerce")
    df["event_observed_2022"] = ((left == 1) & (leave <= 2022)).astype(int)
    duration_2022 = np.where(df["event_observed_2022"].eq(1), leave - aliyah, 2022 - aliyah + 1)
    zero_duration_events = int(((df["event_observed_2022"] == 1) & (duration_2022 == 0)).sum())
    duration_2022 = np.where(duration_2022 == 0, 0.5, duration_2022)
    df["survival_duration_years_2022"] = duration_2022

    df["event_observed_2025"] = ((left == 1) & (leave <= 2025)).astype(int)
    duration_2025 = np.where(df["event_observed_2025"].eq(1), leave - aliyah, 2025 - aliyah + 1)
    zero_duration_events_2025 = int(((df["event_observed_2025"] == 1) & (duration_2025 == 0)).sum())
    duration_2025 = np.where(duration_2025 == 0, 0.5, duration_2025)
    df["survival_duration_years_2025"] = duration_2025

    info = {
        "input_rows": len(df),
        "typicality_cols_removed": typicality_cols,
        "passport_missing_count": passport_missing_count,
        "passport_missing_pct": passport_missing_pct,
        "passport_median": passport_median,
        "passport_departure_present": passport_departure_present,
        "passport_departure_missing": passport_departure_missing,
        "employability_missing_count": int(emp_original_missing.sum()),
        "employability_missing_pct": emp_original_missing.mean() * 100,
        "child_missing_employability_count": int(child_missing.sum()),
        "adult_missing_employability_count": int(adult_missing.sum()),
        "child_missing_share_of_employability_missing": float(child_missing.sum() / emp_original_missing.sum() * 100),
        "adult_emp_median": adult_emp_median,
        "zero_duration_events_2022_corrected": zero_duration_events,
        "zero_duration_events_2025_corrected": zero_duration_events_2025,
    }
    return df, info


def write_hazard_ready(df: pd.DataFrame) -> None:
    df.to_csv(HAZARD_READY, index=False)


def survival_validation(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for horizon in [2022, 2025]:
        event_col = f"event_observed_{horizon}"
        duration_col = f"survival_duration_years_{horizon}"
        rows.append(
            {
                "horizon": horizon,
                "event_variable": event_col,
                "duration_variable": duration_col,
                "event_count": int(df[event_col].sum()),
                "censored_count": int((1 - df[event_col]).sum()),
                "departure_rate": float(df[event_col].mean()),
                "negative_durations": int((df[duration_col] < 0).sum()),
                "zero_or_invalid_durations": int((df[duration_col] <= 0).sum()),
                "minimum_duration": float(df[duration_col].min()),
                "maximum_duration": float(df[duration_col].max()),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(SURVIVAL_VALIDATION, index=False)
    return out


def write_prep_report(df: pd.DataFrame, info: dict, validation: pd.DataFrame) -> None:
    duplicate_ids = int(df["immigrant_id"].duplicated().sum())
    no_2023_2025_aliyah = int(df["aliyah_year"].isin([2023, 2024, 2025]).sum())
    md = f"""# Hazard Feature Preparation Report

Generated: {datetime.now().isoformat(timespec="seconds")}

Input dataset: `{MODEL_READY.name}`

Output dataset: `{HAZARD_READY.name}`

No hazard model was run during feature-preparation steps.

## Part 1: Service Typicality Removed

Removed service-typicality summary variables:

{chr(10).join(f'- `{c}`' for c in info['typicality_cols_removed']) if info['typicality_cols_removed'] else '- None present in model-ready dataset'}

Decision: service typicality is a meta-feature derived from service-use patterns. Because individual service-use flags are already included, keeping service typicality may duplicate information and reduce interpretability.

## Part 2: Passport Strength Missingness

- Missing count: `{info['passport_missing_count']:,}`
- Missing percent: `{info['passport_missing_pct']:.2f}%`
- Median used for imputation: `{info['passport_median']:.6f}`
- Departure rate when passport present: `{info['passport_departure_present']:.2%}`
- Departure rate when passport missing: `{info['passport_departure_missing']:.2%}`

Missingness reflects historical passport-source availability, especially historical-origin and 1990s coverage limitations, not individual immigrant behavior. Rows were not dropped, and missing values were not replaced with zero. `passport_strength_missing_indicator` records original missingness.

## Part 3: Employability Missingness

- Missing count: `{info['employability_missing_count']:,}`
- Missing percent: `{info['employability_missing_pct']:.2f}%`
- Missing among children: `{info['child_missing_employability_count']:,}`
- Missing among adults: `{info['adult_missing_employability_count']:,}`
- Percent of employability missingness explained by children: `{info['child_missing_share_of_employability_missing']:.2f}%`
- Adult median used for imputation: `{info['adult_emp_median']:.6f}`

Child missingness is treated as not applicable rather than random missingness because employability is not conceptually meaningful for children at Aliyah. For children with missing employability, `implied_employability_score` is set to `0` on the normalized scale and `employability_not_applicable_indicator` is set to `1`. Adult missingness is median-imputed and marked with `employability_missing_indicator`.

## Part 4: Hazard-Ready Dataset Validation

- Row count: `{len(df):,}`
- Duplicate immigrant IDs: `{duplicate_ids:,}`
- 2023-2025 Aliyah years: `{no_2023_2025_aliyah:,}`
- Passport missing after imputation: `{int(df['passport_strength_score'].isna().sum()):,}`
- Employability missing after imputation: `{int(df['implied_employability_score'].isna().sum()):,}`
- Service typicality columns remaining: `{len([c for c in df.columns if 'typicality' in c or 'service_typicality' in c]):,}`

## Part 5: Survival Structure

Main model uses administrative censoring at 2022.

Same-year departures produced zero calendar-year durations under the requested formula. These were assigned a 0.5-year duration to satisfy Cox model positivity while preserving same-year departure ordering.

Validation table written to `{SURVIVAL_VALIDATION.name}`.

{markdown_table(validation)}
"""
    PREP_REPORT.write_text(md, encoding="utf-8")


def make_model_matrix(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    covariates = BASE_NUMERIC + SERVICE_COLS + CATEGORICAL
    model = df[[COX_DURATION, COX_EVENT, *covariates]].copy()
    # Remaining non-target missingness: median for numeric, Unknown for categorical.
    numeric_imputations = {}
    for col in BASE_NUMERIC + SERVICE_COLS:
        model[col] = pd.to_numeric(model[col], errors="coerce")
        if model[col].isna().any():
            median = float(model[col].median())
            numeric_imputations[col] = {"missing": int(model[col].isna().sum()), "median": median}
            model[col] = model[col].fillna(median)
    for col in CATEGORICAL:
        model[col] = model[col].astype("object").where(model[col].notna(), "Unknown")
    model = pd.get_dummies(model, columns=CATEGORICAL, drop_first=True, dtype=float)
    constant_cols = [c for c in model.columns if c not in [COX_DURATION, COX_EVENT] and model[c].nunique(dropna=False) <= 1]
    if constant_cols:
        model = model.drop(columns=constant_cols)
    near_constant_cols = []
    for col in model.columns:
        if col in [COX_DURATION, COX_EVENT]:
            continue
        freq = model[col].value_counts(normalize=True, dropna=False)
        if len(freq) <= 1 or float(freq.iloc[0]) > 0.999:
            near_constant_cols.append(col)
    if near_constant_cols:
        model = model.drop(columns=near_constant_cols)
    info = {
        "numeric_imputations": numeric_imputations,
        "constant_cols_dropped": constant_cols,
        "near_constant_cols_dropped": near_constant_cols,
    }
    return model, info


def fit_cox(model: pd.DataFrame) -> tuple[CoxPHFitter, pd.DataFrame]:
    cph = CoxPHFitter(penalizer=0.01)
    cph.fit(model, duration_col=COX_DURATION, event_col=COX_EVENT, batch_mode=True, show_progress=False)
    summary = cph.summary.reset_index().rename(columns={"covariate": "variable"})
    results = summary[
        [
            "variable",
            "coef",
            "exp(coef)",
            "exp(coef) lower 95%",
            "exp(coef) upper 95%",
            "se(coef)",
            "z",
            "p",
        ]
    ].rename(
        columns={
            "exp(coef)": "hazard_ratio",
            "exp(coef) lower 95%": "ci_lower_95",
            "exp(coef) upper 95%": "ci_upper_95",
            "se(coef)": "standard_error",
            "p": "p_value",
        }
    )
    results["raw_model_term"] = results["variable"]
    results["variable"] = results["raw_model_term"].map(clean_term)
    results["variable_label"] = results["raw_model_term"].map(label_term)
    results["category"] = results["raw_model_term"].map(variable_category)
    results.drop(columns=["raw_model_term"]).to_csv(RESULTS, index=False)
    return cph, results


def variable_category(var: str) -> str:
    if var in ["age_at_aliyah", "implied_employability_score", "is_child_at_aliyah", "employability_not_applicable_indicator", "employability_missing_indicator"] or var.startswith("gender_") or var.startswith("family_type_") or var.startswith("profession_bucket_"):
        return "baseline"
    if var in ["gdp_gap_ratio", "jewish_population_log", "passport_strength_score", "passport_strength_missing_indicator", "antisemitism_score", "inflation_pct_at_aliyah", "unemployment_pct_at_aliyah"]:
        return "pre_aliyah"
    if var in SERVICE_COLS:
        return "services"
    return "baseline"


def ph_diagnostics(cph: CoxPHFitter, model: pd.DataFrame) -> pd.DataFrame:
    if len(model) > 50_000:
        sample = model.sample(n=50_000, random_state=20260607)
        diag_cph = CoxPHFitter(penalizer=0.01)
        diag_cph.fit(sample, duration_col=COX_DURATION, event_col=COX_EVENT, batch_mode=True, show_progress=False)
    else:
        sample = model
        diag_cph = cph
    test = proportional_hazard_test(diag_cph, sample, time_transform="rank")
    out = test.summary.reset_index().rename(columns={"index": "variable", "p": "p_value"})
    out["raw_model_term"] = out["variable"]
    out["variable"] = out["raw_model_term"].map(clean_term)
    out["variable_label"] = out["raw_model_term"].map(label_term)
    out["violates_ph_p_lt_0_05"] = out["p_value"] < 0.05
    out["diagnostic_sample_rows"] = len(sample)
    return out


def write_model_reports(cph: CoxPHFitter, results: pd.DataFrame, ph: pd.DataFrame, model: pd.DataFrame, matrix_info: dict, validation: pd.DataFrame) -> None:
    events = int(model[COX_EVENT].sum())
    censored = int((1 - model[COX_EVENT]).sum())
    top_increase = results.sort_values("hazard_ratio", ascending=False).head(10)
    top_decrease = results.sort_values("hazard_ratio", ascending=True).head(10)
    sig = results[results["p_value"] < 0.05].copy()
    SUMMARY.write_text(
        f"""# Cox Hazard Main Summary

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset: `{HAZARD_READY.name}`

Duration: `{COX_DURATION}`

Event: `{COX_EVENT}`

## Model Fit

- Cox model ran successfully: `True`
- Rows used: `{len(model):,}`
- Events: `{events:,}`
- Censored: `{censored:,}`
- Concordance index: `{cph.concordance_index_:.4f}`
- Penalizer: `0.01`

## Numeric Imputation Used Only For Remaining Non-target Covariate Missingness

{chr(10).join(f"- `{k}`: {v['missing']:,} missing, median {v['median']:.6f}" for k, v in matrix_info['numeric_imputations'].items()) if matrix_info['numeric_imputations'] else "- None"}

## Low-Variance Columns Dropped Before Fitting

{chr(10).join(f"- `{c}`" for c in matrix_info.get('near_constant_cols_dropped', [])) if matrix_info.get('near_constant_cols_dropped') else "- None"}

## Largest Hazard-Ratio Increases

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, p={r.p_value:.3g}" for r in top_increase.itertuples(index=False))}

## Largest Hazard-Ratio Decreases

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, p={r.p_value:.3g}" for r in top_decrease.itertuples(index=False))}

## Statistically Significant Variables

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, 95% CI [{r.ci_lower_95:.3f}, {r.ci_upper_95:.3f}], p={r.p_value:.3g}" for r in sig.itertuples(index=False)) if len(sig) else "- None at p < 0.05"}
""",
        encoding="utf-8",
    )
    violators = ph[ph["violates_ph_p_lt_0_05"]]
    DIAGNOSTICS.write_text(
        f"""# Cox Hazard Diagnostics

Generated: {datetime.now().isoformat(timespec="seconds")}

## Requested Diagnostics

- Hazard ratios: `{RESULTS.name}`
- 95% confidence intervals: `{RESULTS.name}`
- p-values: `{RESULTS.name}`
- Concordance index: `{cph.concordance_index_:.4f}`
- Rows used: `{len(model):,}`
- Events: `{events:,}`
- Censored: `{censored:,}`

## Proportional Hazards Assumption Test

Method: lifelines scaled Schoenfeld residual rank-transform test. For computational stability on the full 1.6M-row cohort, the PH test refits the same Cox specification on a deterministic 50,000-row diagnostic sample when the model matrix exceeds 50,000 rows. Main hazard ratios still come from the full-cohort model.

Variables violating PH assumption at p < 0.05:

{chr(10).join(f"- `{r.variable}`: test statistic {r.test_statistic:.3f}, p={r.p_value:.3g}" for r in violators.itertuples(index=False)) if len(violators) else "- None"}

Full PH test table:

{markdown_table(ph.drop(columns=["raw_model_term"], errors="ignore"))}

## Notes

With a very large sample, small deviations can become statistically significant. Variables flagged here should be interpreted as diagnostics requiring sensitivity checks, not automatic exclusion.
""",
        encoding="utf-8",
    )


def draw_text(draw, xy, text, fnt, fill=(28, 38, 44)):
    draw.text(xy, text, font=fnt, fill=fill)


def forest_plot(results: pd.DataFrame) -> None:
    plot_df = results.copy()
    plot_df = plot_df[np.isfinite(plot_df["hazard_ratio"]) & np.isfinite(plot_df["ci_lower_95"]) & np.isfinite(plot_df["ci_upper_95"])]
    plot_df["abs_log_hr"] = np.abs(np.log(plot_df["hazard_ratio"]))
    # Keep readable: top 35 by effect size plus core variables if present.
    plot_df = plot_df.sort_values(["category", "abs_log_hr"], ascending=[True, False]).head(40)
    plot_df = plot_df.iloc[::-1]
    width = 1800
    row_h = 42
    top = 120
    height = top + len(plot_df) * row_h + 120
    left = 650
    right = 1640
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title = font(36, True)
    label = font(17, True)
    small = font(15)
    draw_text(draw, (50, 35), "Cox Hazard Ratios: Main Model", title)
    draw_text(draw, (50, 78), "Hazard ratios with 95% confidence intervals; grouped by variable category.", small, (76, 92, 102))
    x_min, x_max = 0.5, 2.0
    def x_pos(hr):
        hr = min(max(hr, x_min), x_max)
        return left + (math.log(hr) - math.log(x_min)) / (math.log(x_max) - math.log(x_min)) * (right - left)
    ref = x_pos(1.0)
    draw.line((ref, top - 30, ref, height - 70), fill=(40, 40, 40), width=3)
    draw_text(draw, (ref + 8, top - 52), "HR = 1", small)
    cat_colors = {"baseline": (68, 126, 166), "pre_aliyah": (59, 122, 87), "services": (217, 144, 88)}
    for i, row in enumerate(plot_df.itertuples(index=False)):
        y = top + i * row_h
        color = cat_colors.get(row.category, (100, 100, 100))
        for li, line in enumerate(wrap(row.variable_label, 40)[:2]):
            draw_text(draw, (50, y + li * 18), line, label if li == 0 else small)
        xl, xm, xu = x_pos(row.ci_lower_95), x_pos(row.hazard_ratio), x_pos(row.ci_upper_95)
        draw.line((xl, y + 16, xu, y + 16), fill=color, width=4)
        draw.ellipse((xm - 7, y + 9, xm + 7, y + 23), fill=color)
        draw_text(draw, (right + 20, y + 3), f"{row.hazard_ratio:.2f} [{row.ci_lower_95:.2f}, {row.ci_upper_95:.2f}]", small)
    draw_text(draw, (left, height - 52), "0.5", small)
    draw_text(draw, (ref - 12, height - 52), "1.0", small)
    draw_text(draw, (right - 24, height - 52), "2.0", small)
    img.save(FOREST, quality=96)


def km_curve(df: pd.DataFrame) -> None:
    work = df[[COX_DURATION, COX_EVENT, "gdp_gap_ratio"]].dropna().copy()
    work["group"] = pd.qcut(work["gdp_gap_ratio"], q=3, labels=["Low GDP gap", "Middle GDP gap", "High GDP gap"], duplicates="drop")
    width, height = 1500, 980
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title = font(36, True)
    small = font(18)
    draw_text(draw, (55, 35), "Survival Curve by GDP Gap Group", title)
    draw_text(draw, (55, 78), "Kaplan-Meier style survival under 2022 administrative censoring.", small, (76, 92, 102))
    x0, y0, x1, y1 = 130, 150, 1320, 850
    draw.rectangle((x0, y0, x1, y1), outline=(190, 200, 210), width=2)
    max_t = float(work[COX_DURATION].max())
    colors = [(68, 126, 166), (59, 122, 87), (217, 144, 88)]
    for gi, (group, sub) in enumerate(work.groupby("group", observed=True)):
        times = np.sort(sub[COX_DURATION].unique())
        surv = 1.0
        points = [(x0, y0)]
        at_risk = len(sub)
        prev_t = 0
        for t in times:
            d = int(((sub[COX_DURATION] == t) & (sub[COX_EVENT] == 1)).sum())
            c = int(((sub[COX_DURATION] == t) & (sub[COX_EVENT] == 0)).sum())
            if at_risk > 0 and d > 0:
                surv *= (1 - d / at_risk)
            px = x0 + (float(t) / max_t) * (x1 - x0)
            py = y1 - surv * (y1 - y0)
            points.append((px, py))
            at_risk -= d + c
            prev_t = t
        if len(points) > 1:
            draw.line(points, fill=colors[gi], width=5)
        draw_text(draw, (1360, 190 + gi * 38), str(group), small, colors[gi])
    draw_text(draw, (x0, y1 + 25), "0", small)
    draw_text(draw, (x1 - 30, y1 + 25), f"{max_t:.0f} years", small)
    draw_text(draw, (40, y0 - 5), "1.0", small)
    draw_text(draw, (40, y1 - 10), "0.0", small)
    img.save(SURVIVAL_CURVE, quality=96)


def event_summary_plot(validation: pd.DataFrame) -> None:
    row = validation[validation["horizon"] == 2022].iloc[0]
    events, censored = int(row.event_count), int(row.censored_count)
    width, height = 1300, 850
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title = font(38, True)
    big = font(46, True)
    label = font(22, True)
    small = font(18)
    draw_text(draw, (55, 42), "Event and Censoring Summary", title)
    draw_text(draw, (55, 92), "Main hazard model uses administrative censoring at end of 2022.", small, (76, 92, 102))
    total = events + censored
    x0, y0, bar_w, bar_h = 150, 250, 1000, 110
    event_w = int(events / total * bar_w)
    draw.rectangle((x0, y0, x0 + event_w, y0 + bar_h), fill=(178, 58, 72))
    draw.rectangle((x0 + event_w, y0, x0 + bar_w, y0 + bar_h), fill=(68, 126, 166))
    draw_text(draw, (170, 430), "Events observed by 2022", label)
    draw_text(draw, (170, 468), f"{events:,} ({events/total:.1%})", big, (178, 58, 72))
    draw_text(draw, (700, 430), "Censored by 2022", label)
    draw_text(draw, (700, 468), f"{censored:,} ({censored/total:.1%})", big, (68, 126, 166))
    draw_text(draw, (150, 640), f"Total rows: {total:,}", label)
    draw_text(draw, (150, 682), f"Minimum duration: {row.minimum_duration:.1f} years", small)
    draw_text(draw, (150, 712), f"Maximum duration: {row.maximum_duration:.1f} years", small)
    img.save(EVENT_SUMMARY, quality=96)


def write_interpretation(results: pd.DataFrame, cph: CoxPHFitter, ph: pd.DataFrame, validation: pd.DataFrame) -> None:
    sig = results[results["p_value"] < 0.05].copy()
    higher = sig[sig["hazard_ratio"] > 1].sort_values("hazard_ratio", ascending=False).head(10)
    lower = sig[sig["hazard_ratio"] < 1].sort_values("hazard_ratio", ascending=True).head(10)
    cautious = ph[ph["violates_ph_p_lt_0_05"]]["variable"].tolist()
    INTERPRETATION.write_text(
        f"""# Hazard Model Interpretation

Generated: {datetime.now().isoformat(timespec="seconds")}

## What The Model Estimates

The Cox proportional hazards model estimates whether each covariate is associated with higher or lower departure risk over time, using administrative censoring at the end of 2022.

The model does not estimate causal effects.

## Variables Associated With Higher Departure Risk

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, p={r.p_value:.3g}" for r in higher.itertuples(index=False)) if len(higher) else "- None statistically significant at p < 0.05"}

## Variables Associated With Lower Departure Risk

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, p={r.p_value:.3g}" for r in lower.itertuples(index=False)) if len(lower) else "- None statistically significant at p < 0.05"}

## Statistically Significant Results

Full results are in `{RESULTS.name}`. Because the sample is very large, statistical significance should be interpreted together with effect size and theoretical relevance.

## Results To Interpret Cautiously

Variables flagged by the proportional hazards diagnostic should be interpreted cautiously:

{chr(10).join(f"- `{v}`" for v in cautious) if cautious else "- None"}

## What Cannot Be Concluded Causally

The model shows associations with departure risk. It cannot prove that any service, macroeconomic condition, or pre-Aliyah context variable causes departure. Service-use variables may reflect selection into support services, underlying need, or administrative eligibility.

## Main Model Counts

{markdown_table(validation[validation['horizon'].eq(2022)])}
""",
        encoding="utf-8",
    )


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df, prep_info = load_and_prepare()
    write_hazard_ready(df)
    validation = survival_validation(df)
    write_prep_report(df, prep_info, validation)
    model, matrix_info = make_model_matrix(df)
    cph, results = fit_cox(model)
    ph = ph_diagnostics(cph, model)
    ph.drop(columns=["raw_model_term"], errors="ignore").to_csv(ROOT / "cox_hazard_ph_test.csv", index=False)
    write_model_reports(cph, results, ph, model, matrix_info, validation)
    forest_plot(results)
    km_curve(df)
    event_summary_plot(validation)
    write_interpretation(results, cph, ph, validation)
    print(f"Wrote {HAZARD_READY.name}")
    print(f"Wrote {PREP_REPORT.name}")
    print(f"Wrote {SURVIVAL_VALIDATION.name}")
    print(f"Wrote {RESULTS.name}")
    print(f"Wrote {SUMMARY.name}")
    print(f"Wrote {DIAGNOSTICS.name}")
    print(f"Wrote {INTERPRETATION.name}")
    print(f"Rows used: {len(model):,}; events: {int(model[COX_EVENT].sum()):,}; c-index: {cph.concordance_index_:.4f}")


if __name__ == "__main__":
    main()
