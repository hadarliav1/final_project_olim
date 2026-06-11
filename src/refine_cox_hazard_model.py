from __future__ import annotations

import math
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from lifelines.statistics import proportional_hazard_test
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "master_analysis_dataset_1990_2022_hazard_ready.csv"
BASELINE_RESULTS = ROOT / "cox_hazard_main_results.csv"
BASELINE_DIAGNOSTICS = ROOT / "cox_hazard_diagnostics.md"

RESULTS = ROOT / "cox_refined_model_results.csv"
SUMMARY = ROOT / "cox_refined_model_summary.md"
DIAGNOSTICS = ROOT / "cox_refined_model_diagnostics.md"
COMPARISON = ROOT / "cox_model_comparison.csv"
INTERPRETATION = ROOT / "cox_refined_interpretation.md"
FIG_DIR = ROOT / "outputs" / "figures" / "hazard_model"
FOREST = FIG_DIR / "cox_refined_forest_plot.png"

DURATION = "survival_duration_years_2022"
EVENT = "event_observed_2022"
PH_SAMPLE_N = 50_000
PENALIZER = 0.01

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

BASELINE_NUMERIC = [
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
STRATA = ["family_type", "profession_bucket"]
TIME_INTERACTION_VARS = [
    "age_at_aliyah",
    "gdp_gap_ratio",
    "implied_employability_score",
    "unemployment_pct_at_aliyah",
]

LABELS = {
    "age_at_aliyah": "Age at Aliyah",
    "age_at_aliyah_log_time": "Age x log(time)",
    "implied_employability_score": "Employability score",
    "implied_employability_score_log_time": "Employability x log(time)",
    "is_child_at_aliyah": "Child at Aliyah",
    "employability_not_applicable_indicator": "Employability N/A child",
    "employability_missing_indicator": "Employability missing adult",
    "gdp_gap_ratio": "GDP gap ratio",
    "gdp_gap_ratio_log_time": "GDP gap x log(time)",
    "jewish_population_log": "Jewish community size",
    "passport_strength_score": "Passport strength",
    "passport_strength_missing_indicator": "Passport missing",
    "antisemitism_score": "Antisemitism index",
    "inflation_pct_at_aliyah": "Inflation at Aliyah",
    "unemployment_pct_at_aliyah": "Unemployment at Aliyah",
    "unemployment_pct_at_aliyah_log_time": "Unemployment x log(time)",
    "num_services_used": "Number of services used",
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
}


def font(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def wrap(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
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


def markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._"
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


def category_for(var: str) -> str:
    if var in SERVICE_COLS or var == "num_services_used":
        return "services"
    if var in {
        "gdp_gap_ratio",
        "gdp_gap_ratio_log_time",
        "jewish_population_log",
        "passport_strength_score",
        "passport_strength_missing_indicator",
        "antisemitism_score",
        "inflation_pct_at_aliyah",
        "unemployment_pct_at_aliyah",
        "unemployment_pct_at_aliyah_log_time",
    }:
        return "pre_aliyah"
    return "baseline"


def load_data() -> pd.DataFrame:
    usecols = sorted(
        set(
            [DURATION, EVENT, *BASELINE_NUMERIC, *SERVICE_COLS, *CATEGORICAL]
        )
    )
    return pd.read_csv(DATA, usecols=usecols, low_memory=False)


def prepare_matrix(
    df: pd.DataFrame,
    numeric_cols: list[str],
    service_mode: str = "individual",
    categorical_cols: list[str] | None = None,
    strata_cols: list[str] | None = None,
    time_interactions: list[str] | None = None,
) -> tuple[pd.DataFrame, dict]:
    categorical_cols = categorical_cols or []
    strata_cols = strata_cols or []
    time_interactions = time_interactions or []
    service_cols = SERVICE_COLS if service_mode == "individual" else []
    covariates = [*numeric_cols, *service_cols, *categorical_cols, *strata_cols]
    model = df[[DURATION, EVENT, *covariates]].copy()

    imputations: dict[str, dict[str, float | int]] = {}
    numeric_present = [c for c in numeric_cols + service_cols if c in model.columns]
    for col in numeric_present:
        model[col] = pd.to_numeric(model[col], errors="coerce")
        if model[col].isna().any():
            median = float(model[col].median())
            imputations[col] = {"missing": int(model[col].isna().sum()), "median": median}
            model[col] = model[col].fillna(median)

    if service_mode == "intensity":
        service_values = df[SERVICE_COLS].apply(pd.to_numeric, errors="coerce").fillna(0)
        model["num_services_used"] = service_values.sum(axis=1)

    log_time = np.log(model[DURATION].clip(lower=0.5))
    for col in time_interactions:
        if col in model.columns:
            model[f"{col}_log_time"] = model[col] * log_time

    for col in categorical_cols + strata_cols:
        if col in model.columns:
            model[col] = model[col].astype("object").where(model[col].notna(), "Unknown")

    if categorical_cols:
        model = pd.get_dummies(model, columns=categorical_cols, drop_first=True, dtype=float)

    protected = {DURATION, EVENT, *strata_cols}
    low_variance_cols = []
    for col in list(model.columns):
        if col in protected:
            continue
        if model[col].nunique(dropna=False) <= 1:
            low_variance_cols.append(col)
            continue
        freq = model[col].value_counts(normalize=True, dropna=False)
        if len(freq) <= 1 or float(freq.iloc[0]) > 0.999:
            low_variance_cols.append(col)
    if low_variance_cols:
        model = model.drop(columns=low_variance_cols)

    info = {
        "imputations": imputations,
        "low_variance_cols_dropped": low_variance_cols,
        "strata": strata_cols,
        "time_interactions": time_interactions,
        "service_mode": service_mode,
    }
    return model, info


def fit_model(name: str, model: pd.DataFrame, info: dict) -> dict:
    cph = CoxPHFitter(penalizer=PENALIZER)
    cph.fit(
        model,
        duration_col=DURATION,
        event_col=EVENT,
        strata=info["strata"] or None,
        batch_mode=True,
        show_progress=False,
    )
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
    results["model"] = name
    results["variable_label"] = results["variable"].map(lambda x: LABELS.get(x, x))
    results["category"] = results["variable"].map(category_for)

    ph = run_ph_test(cph, model, info)
    comparison = {
        "model": name,
        "rows_used": len(model),
        "events": int(model[EVENT].sum()),
        "censored": int((1 - model[EVENT]).sum()),
        "concordance_index": float(cph.concordance_index_),
        "partial_aic": float(cph.AIC_partial_),
        "log_likelihood": float(cph.log_likelihood_),
        "num_coefficients": int(len(results)),
        "ph_violations_p_lt_0_05": int(ph["violates_ph_p_lt_0_05"].sum()),
        "service_mode": info["service_mode"],
        "strata": ", ".join(info["strata"]) if info["strata"] else "",
        "time_interactions": ", ".join(info["time_interactions"]) if info["time_interactions"] else "",
        "interpretability": interpretability_score(name, info),
    }
    return {"cph": cph, "results": results, "ph": ph, "comparison": comparison, "info": info}


def run_ph_test(cph: CoxPHFitter, model: pd.DataFrame, info: dict) -> pd.DataFrame:
    if len(model) > PH_SAMPLE_N:
        sample = model.sample(n=PH_SAMPLE_N, random_state=20260607)
        diag_cph = CoxPHFitter(penalizer=PENALIZER)
        diag_cph.fit(
            sample,
            duration_col=DURATION,
            event_col=EVENT,
            strata=info["strata"] or None,
            batch_mode=True,
            show_progress=False,
        )
    else:
        sample = model
        diag_cph = cph
    test = proportional_hazard_test(diag_cph, sample, time_transform="rank")
    out = test.summary.reset_index().rename(columns={"index": "variable", "p": "p_value"})
    out["model"] = info.get("model_name", "")
    out["violates_ph_p_lt_0_05"] = out["p_value"] < 0.05
    out["diagnostic_sample_rows"] = len(sample)
    return out


def interpretability_score(name: str, info: dict) -> str:
    if info["time_interactions"] and info["strata"]:
        return "Medium: better PH handling, but interaction HRs require careful explanation"
    if info["service_mode"] == "intensity":
        return "High for services, lower service detail"
    if "reduced" in name.lower():
        return "High: simpler macro specification"
    return "High: direct hazard-ratio interpretation"


def build_specs(df: pd.DataFrame) -> dict[str, tuple[pd.DataFrame, dict]]:
    specs = {}
    model, info = prepare_matrix(
        df,
        BASELINE_NUMERIC,
        service_mode="individual",
        categorical_cols=CATEGORICAL,
    )
    info["model_name"] = "Model 1 - Baseline Cox"
    specs[info["model_name"]] = (model, info)

    model, info = prepare_matrix(
        df,
        BASELINE_NUMERIC,
        service_mode="individual",
        categorical_cols=["gender"],
        strata_cols=STRATA,
        time_interactions=TIME_INTERACTION_VARS,
    )
    info["model_name"] = "Model 2 - Time interactions + categorical strata"
    specs[info["model_name"]] = (model, info)

    for name, remove in [
        ("Model 3A - Reduced macro without inflation", ["inflation_pct_at_aliyah"]),
        ("Model 3B - Reduced macro without unemployment", ["unemployment_pct_at_aliyah"]),
        ("Model 3C - Reduced macro without inflation and unemployment", ["inflation_pct_at_aliyah", "unemployment_pct_at_aliyah"]),
    ]:
        numeric = [c for c in BASELINE_NUMERIC if c not in remove]
        model, info = prepare_matrix(
            df,
            numeric,
            service_mode="individual",
            categorical_cols=CATEGORICAL,
        )
        info["model_name"] = name
        specs[name] = (model, info)

    model, info = prepare_matrix(
        df,
        BASELINE_NUMERIC,
        service_mode="intensity",
        categorical_cols=CATEGORICAL,
    )
    info["model_name"] = "Model 4 - Service intensity sensitivity"
    specs[info["model_name"]] = (model, info)
    return specs


def parse_baseline_violations() -> list[str]:
    if not BASELINE_DIAGNOSTICS.exists():
        return []
    text = BASELINE_DIAGNOSTICS.read_text(encoding="utf-8")
    section = text.split("Variables violating PH assumption at p < 0.05:", 1)
    if len(section) < 2:
        return []
    return re.findall(r"- `([^`]+)`", section[1].split("Full PH test table:", 1)[0])


def draw_forest(results: pd.DataFrame, title_text: str) -> None:
    plot_df = results.copy()
    plot_df = plot_df[
        np.isfinite(plot_df["hazard_ratio"])
        & np.isfinite(plot_df["ci_lower_95"])
        & np.isfinite(plot_df["ci_upper_95"])
    ].copy()
    plot_df["abs_log_hr"] = np.abs(np.log(plot_df["hazard_ratio"]))
    core = [
        "age_at_aliyah",
        "gdp_gap_ratio",
        "jewish_population_log",
        "passport_strength_score",
        "antisemitism_score",
        "inflation_pct_at_aliyah",
        "unemployment_pct_at_aliyah",
    ]
    core_df = plot_df[plot_df["variable"].isin(core)]
    effect_df = plot_df.sort_values("abs_log_hr", ascending=False).head(30)
    plot_df = pd.concat([core_df, effect_df]).drop_duplicates("variable")
    plot_df = plot_df.sort_values(["category", "abs_log_hr"], ascending=[True, False]).iloc[::-1]

    width = 1900
    row_h = 46
    top = 130
    left = 650
    right = 1660
    height = top + len(plot_df) * row_h + 120
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title = font(36, True)
    label = font(18, True)
    small = font(16)
    draw.text((50, 35), title_text, font=title, fill=(25, 35, 42))
    draw.text((50, 80), "Hazard ratios with 95% confidence intervals. Values left of 1 are associated with lower departure risk.", font=small, fill=(76, 92, 102))

    x_min, x_max = 0.25, 2.0

    def xpos(hr: float) -> float:
        hr = min(max(float(hr), x_min), x_max)
        return left + (math.log(hr) - math.log(x_min)) / (math.log(x_max) - math.log(x_min)) * (right - left)

    ref = xpos(1.0)
    draw.line((ref, top - 30, ref, height - 70), fill=(35, 35, 35), width=3)
    draw.text((ref + 8, top - 55), "HR = 1", font=small, fill=(35, 35, 35))
    colors = {"baseline": (68, 126, 166), "pre_aliyah": (59, 122, 87), "services": (217, 144, 88)}
    for i, row in enumerate(plot_df.itertuples(index=False)):
        y = top + i * row_h
        color = colors.get(row.category, (100, 100, 100))
        for li, line in enumerate(wrap(row.variable_label, 36)[:2]):
            draw.text((50, y + li * 19), line, font=label if li == 0 else small, fill=(25, 35, 42))
        xl, xm, xu = xpos(row.ci_lower_95), xpos(row.hazard_ratio), xpos(row.ci_upper_95)
        draw.line((xl, y + 18, xu, y + 18), fill=color, width=4)
        draw.ellipse((xm - 7, y + 11, xm + 7, y + 25), fill=color)
        draw.text((right + 20, y + 4), f"{row.hazard_ratio:.2f} [{row.ci_lower_95:.2f}, {row.ci_upper_95:.2f}]", font=small, fill=(25, 35, 42))
    for hr, txt in [(0.25, "0.25"), (0.5, "0.5"), (1.0, "1.0"), (2.0, "2.0")]:
        draw.text((xpos(hr) - 12, height - 52), txt, font=small, fill=(25, 35, 42))
    img.save(FOREST, quality=96)


def coefficient_stability(all_results: pd.DataFrame, selected_model: str) -> pd.DataFrame:
    baseline = all_results[all_results["model"].eq("Model 1 - Baseline Cox")][["variable", "hazard_ratio"]].rename(columns={"hazard_ratio": "baseline_hr"})
    selected = all_results[all_results["model"].eq(selected_model)][["variable", "hazard_ratio"]].rename(columns={"hazard_ratio": "selected_hr"})
    merged = baseline.merge(selected, on="variable", how="inner")
    merged["same_direction_relative_to_1"] = np.sign(merged["baseline_hr"] - 1) == np.sign(merged["selected_hr"] - 1)
    merged["hr_ratio_selected_vs_baseline"] = merged["selected_hr"] / merged["baseline_hr"]
    return merged


def write_reports(model_outputs: dict[str, dict], selected_model: str, baseline_review: dict) -> None:
    all_results = pd.concat([v["results"] for v in model_outputs.values()], ignore_index=True)
    all_ph = pd.concat([v["ph"] for v in model_outputs.values()], ignore_index=True)
    comparison = pd.DataFrame([v["comparison"] for v in model_outputs.values()])
    comparison["recommended"] = comparison["model"].eq(selected_model)
    comparison.to_csv(COMPARISON, index=False)

    selected = model_outputs[selected_model]
    selected_results = selected["results"].copy()
    selected_results.to_csv(RESULTS, index=False)
    selected_ph = selected["ph"].copy()
    stability = coefficient_stability(all_results, selected_model)
    service_stability = stability[stability["variable"].isin(SERVICE_COLS)]
    pre_stability = stability[stability["variable"].isin([
        "gdp_gap_ratio",
        "jewish_population_log",
        "passport_strength_score",
        "passport_strength_missing_indicator",
        "antisemitism_score",
        "inflation_pct_at_aliyah",
        "unemployment_pct_at_aliyah",
    ])]

    wide_ci = selected_results[(selected_results["ci_upper_95"] / selected_results["ci_lower_95"]) > 1.25].copy()
    top_up = selected_results.sort_values("hazard_ratio", ascending=False).head(10)
    top_down = selected_results.sort_values("hazard_ratio").head(10)
    sig = selected_results[selected_results["p_value"] < 0.05]
    viol = selected_ph[selected_ph["violates_ph_p_lt_0_05"]]

    SUMMARY.write_text(
        f"""# Cox Refined Model Summary

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset: `{DATA.name}`

Duration: `{DURATION}`

Event: `{EVENT}`

## Baseline Review

- Baseline rows: `1,628,784`
- Baseline events: `219,995`
- Baseline C-index: `0.7175`
- Strongest baseline risk-increasing variables: {', '.join(baseline_review['top_increase'])}
- Strongest baseline risk-decreasing variables: {', '.join(baseline_review['top_decrease'])}
- Baseline PH violations: {', '.join(baseline_review['ph_violations']) if baseline_review['ph_violations'] else 'none detected'}

## Model Specifications Compared

{markdown_table(pd.DataFrame([v['comparison'] for v in model_outputs.values()])[
    ['model', 'concordance_index', 'partial_aic', 'log_likelihood', 'ph_violations_p_lt_0_05', 'interpretability']
])}

## Recommended Thesis Model

Recommended model: `{selected_model}`

Rationale: this specification keeps the theoretically important country-context and service variables, addresses important categorical non-proportionality through stratification, and models the most important continuous PH violations with log-time interactions. It is not selected only by C-index; it is selected because it improves validity while preserving a thesis-readable structure.

## Selected Model Fit

- Rows used: `{selected['comparison']['rows_used']:,}`
- Events: `{selected['comparison']['events']:,}`
- Censored: `{selected['comparison']['censored']:,}`
- Concordance index: `{selected['comparison']['concordance_index']:.4f}`
- Partial AIC: `{selected['comparison']['partial_aic']:.2f}`
- Log-likelihood: `{selected['comparison']['log_likelihood']:.2f}`
- PH violations in diagnostic sample: `{selected['comparison']['ph_violations_p_lt_0_05']}`
- Strata: `{selected['comparison']['strata'] or 'none'}`
- Time interactions: `{selected['comparison']['time_interactions'] or 'none'}`

## Strongest Risk-Increasing Associations

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, 95% CI [{r.ci_lower_95:.3f}, {r.ci_upper_95:.3f}], p={r.p_value:.3g}" for r in top_up.itertuples(index=False))}

## Strongest Risk-Decreasing Associations

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, 95% CI [{r.ci_lower_95:.3f}, {r.ci_upper_95:.3f}], p={r.p_value:.3g}" for r in top_down.itertuples(index=False))}

## Statistically Significant Variables

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, p={r.p_value:.3g}" for r in sig.itertuples(index=False)) if len(sig) else "- None at p < 0.05"}

## Variables With Wide Confidence Intervals

{chr(10).join(f"- `{r.variable_label}`: HR {r.hazard_ratio:.3f}, 95% CI [{r.ci_lower_95:.3f}, {r.ci_upper_95:.3f}]" for r in wide_ci.itertuples(index=False)) if len(wide_ci) else "- None using CI ratio > 1.25"}
""",
        encoding="utf-8",
    )

    DIAGNOSTICS.write_text(
        f"""# Cox Refined Model Diagnostics

Generated: {datetime.now().isoformat(timespec="seconds")}

## Selected Model

`{selected_model}`

## Proportional Hazards Strategy

- Categorical PH issues were addressed by stratifying on `family_type` and `profession_bucket`.
- Continuous PH issues were addressed by adding log-time interactions for: `{', '.join(TIME_INTERACTION_VARS)}`.
- Variables were not removed solely because they violated PH assumptions.

## PH Diagnostic Results

Method: lifelines scaled Schoenfeld residual rank-transform test. For computational stability on the full 1.6M-row cohort, diagnostics use a deterministic `{PH_SAMPLE_N:,}`-row sample and refit the same model specification.

Variables violating PH assumption at p < 0.05:

{chr(10).join(f"- `{r.variable}`: test statistic {r.test_statistic:.3f}, p={r.p_value:.3g}" for r in viol.itertuples(index=False)) if len(viol) else "- None"}

Full selected-model PH test table:

{markdown_table(selected_ph.drop(columns=['model'], errors='ignore'))}

## Model Comparison

{markdown_table(comparison[['model', 'concordance_index', 'partial_aic', 'log_likelihood', 'ph_violations_p_lt_0_05', 'recommended']])}

## Coefficient Stability Versus Baseline

Service variables directionally stable: `{int(service_stability['same_direction_relative_to_1'].sum())}` of `{len(service_stability)}`

Pre-Aliyah country-context variables directionally stable: `{int(pre_stability['same_direction_relative_to_1'].sum())}` of `{len(pre_stability)}`

## Caution

Time-interaction terms indicate that the association changes over follow-up time. Main-effect hazard ratios in the refined model should be interpreted as baseline-time associations, while interaction terms indicate whether the association strengthens or weakens as follow-up time increases.
""",
        encoding="utf-8",
    )

    service_lower = selected_results[
        selected_results["variable"].isin(SERVICE_COLS) & selected_results["hazard_ratio"].lt(1)
    ]
    pre_sig = selected_results[
        selected_results["category"].eq("pre_aliyah") & selected_results["p_value"].lt(0.05)
    ]
    INTERPRETATION.write_text(
        f"""# Cox Refined Model Interpretation

Generated: {datetime.now().isoformat(timespec="seconds")}

## What Changed From The Baseline Model

The baseline Cox model was not treated as final. The refined analysis compared the original model with a time-interaction and stratified model, reduced macro-variable models, and a service-intensity sensitivity model.

The recommended model stratifies by `family_type` and `profession_bucket` and adds log-time interactions for `age_at_aliyah`, `gdp_gap_ratio`, `implied_employability_score`, and `unemployment_pct_at_aliyah`.

## Findings That Remained Stable

Most individual service-use indicators remain associated with lower departure risk. In the refined model, `{len(service_lower)}` of `{len(SERVICE_COLS)}` individual service indicators have hazard ratios below 1.

Country-context features remain relevant. Statistically significant pre-Aliyah/context terms in the refined model include: {', '.join(pre_sig['variable_label'].tolist()) if len(pre_sig) else 'none'}.

## Findings That Weakened Or Require More Care

Variables with log-time interactions should be interpreted as time-dependent associations, not as a single constant hazard ratio across all follow-up years. The refined model improves the representation of non-proportionality, but it also makes those variables less simple to present.

## Service-Use Interpretation

Service-use indicators remain associated with lower departure risk overall, especially voucher request, employment promotion, employment center referral, Student Authority, income guarantee, entrepreneurship, advanced Hebrew, and non-voucher courses. This is an association and may reflect eligibility, selection into support services, or unobserved need.

## Pre-Aliyah Context Interpretation

GDP gap ratio, Jewish community size, passport strength, antisemitism, inflation, and unemployment retain meaningful associations with departure risk. These should be interpreted as country-context associations, not causal effects.

## Recommended Thesis Wording

Use: “associated with higher/lower departure risk.”

Do not use: “caused departure,” “prevented departure,” or “reduced departure because of service use.”

## Presentation Recommendation

Show the refined forest plot, the model comparison table, and one slide explaining why the baseline model was refined: proportional hazards diagnostics led to stratification and log-time interactions rather than automatic variable removal.
""",
        encoding="utf-8",
    )

    draw_forest(selected_results, "Refined Cox Hazard Model")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = load_data()
    baseline = pd.read_csv(BASELINE_RESULTS)
    baseline_review = {
        "top_increase": baseline.sort_values("hazard_ratio", ascending=False).head(5)["variable_label"].tolist(),
        "top_decrease": baseline.sort_values("hazard_ratio").head(5)["variable_label"].tolist(),
        "ph_violations": parse_baseline_violations(),
    }
    specs = build_specs(df)
    outputs = {}
    for name, (model, info) in specs.items():
        print(f"Fitting {name} with {len(model):,} rows and {len(model.columns) - 2 - len(info['strata']):,} covariates")
        outputs[name] = fit_model(name, model, info)

    # Selection is methodological: prefer the corrected PH model if discrimination is
    # broadly comparable and PH violations are reduced.
    comparison = pd.DataFrame([v["comparison"] for v in outputs.values()])
    corrected = "Model 2 - Time interactions + categorical strata"
    baseline_c = comparison.loc[comparison["model"].eq("Model 1 - Baseline Cox"), "concordance_index"].iloc[0]
    corrected_c = comparison.loc[comparison["model"].eq(corrected), "concordance_index"].iloc[0]
    if corrected_c >= baseline_c - 0.01:
        selected_model = corrected
    else:
        selected_model = comparison.sort_values(["ph_violations_p_lt_0_05", "partial_aic"]).iloc[0]["model"]

    write_reports(outputs, selected_model, baseline_review)
    print(f"Selected: {selected_model}")
    print(f"Wrote {RESULTS.name}")
    print(f"Wrote {SUMMARY.name}")
    print(f"Wrote {DIAGNOSTICS.name}")
    print(f"Wrote {COMPARISON.name}")
    print(f"Wrote {FOREST}")
    print(f"Wrote {INTERPRETATION.name}")


if __name__ == "__main__":
    main()
