from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "master_analysis_dataset_1990_2022_model_ready.csv"
NORMALIZED_SOURCE = ROOT / "master_analysis_dataset_1990_2022_standardized_normalized.csv"
NORMALIZATION_SUMMARY = ROOT / "normalization_summary.csv"

OUT_OVERVIEW = ROOT / "model_ready_dataset_overview.csv"
OUT_MISSING = ROOT / "model_ready_missingness_summary.csv"
OUT_DIST = ROOT / "continuous_feature_distribution_report.csv"
OUT_ROLES = ROOT / "feature_role_mapping.csv"
OUT_NORM_REPORT = ROOT / "normalization_validation_report.md"
OUT_SURVIVAL = ROOT / "survival_readiness_report.md"
OUT_ASSESSMENT = ROOT / "pre_modeling_assessment.md"
FIG_DIR = ROOT / "outputs" / "figures" / "pre_modeling"

CONTINUOUS = [
    "age_at_aliyah",
    "implied_employability_score",
    "gdp_gap_ratio",
    "passport_strength_score",
    "antisemitism_score",
    "jewish_population_log",
    "inflation_pct_at_aliyah",
    "unemployment_pct_at_aliyah",
    "mean_service_typicality_filled",
]

BINARY_SERVICE = [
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

CATEGORICAL = ["gender", "family_type", "profession_bucket", "aliyah_year"]
OUTCOME_SURVIVAL = ["left_israel_original", "leave_year"]
IMPUTED_FEATURES = {"mean_service_typicality_filled"}

LABELS = {
    "age_at_aliyah": "Age at Aliyah",
    "implied_employability_score": "Employability",
    "gdp_gap_ratio": "GDP gap",
    "passport_strength_score": "Passport strength",
    "antisemitism_score": "Antisemitism",
    "jewish_population_log": "Jewish community",
    "inflation_pct_at_aliyah": "Inflation",
    "unemployment_pct_at_aliyah": "Unemployment",
    "mean_service_typicality_filled": "Service timing",
    "gender": "Gender",
    "family_type": "Family type",
    "profession_bucket": "Profession group",
    "aliyah_year": "Aliyah year",
    "left_israel_original": "Departure event",
    "leave_year": "Leave year",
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
}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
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


def count_rows(path: Path) -> int:
    with path.open("rb") as fh:
        return sum(1 for _ in fh) - 1


def missingness(df: pd.DataFrame) -> pd.DataFrame:
    total = len(df)
    rows = []
    for col in df.columns:
        missing = int(df[col].isna().sum())
        pct = missing / total * 100
        if col == "leave_year":
            recommendation = "Expected missingness for censored observations; do not impute as a covariate. Use to derive survival duration for event rows."
        elif col in IMPUTED_FEATURES:
            recommendation = "Use imputed/fill-coded feature as intended."
        elif pct > 10:
            recommendation = "Requires imputation or missingness sensitivity before modeling."
        elif pct > 5:
            recommendation = "Check missingness handling before modeling."
        else:
            recommendation = "No special missingness action required."
        rows.append(
            {
                "feature": col,
                "missing_count": missing,
                "missing_pct": pct,
                "imputation_used": "yes" if col in IMPUTED_FEATURES else "no",
                "missingness_flag": ">10%" if pct > 10 else ">5%" if pct > 5 else "ok",
                "recommendation_before_modeling": recommendation,
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT_MISSING, index=False)
    return out


def overview(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(
        [
            {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "continuous_variables": len([c for c in CONTINUOUS if c in df.columns]),
                "binary_variables": len([c for c in BINARY_SERVICE if c in df.columns]) + 1,
                "categorical_variables": len([c for c in CATEGORICAL if c in df.columns]),
                "outcome_survival_variables": len([c for c in OUTCOME_SURVIVAL if c in df.columns]),
            }
        ]
    )
    out.to_csv(OUT_OVERVIEW, index=False)
    return out


def distribution_report(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in CONTINUOUS:
        x = pd.to_numeric(df[col], errors="coerce")
        rows.append(
            {
                "feature": col,
                "mean": x.mean(),
                "median": x.median(),
                "std": x.std(ddof=0),
                "min": x.min(),
                "max": x.max(),
                "skewness": x.skew(),
                "skewness_interpretation": "highly skewed" if abs(x.skew()) > 1 else "moderately skewed" if abs(x.skew()) > 0.5 else "approximately symmetric",
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT_DIST, index=False)
    return out


def feature_roles(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in df.columns:
        if col in {"left_israel_original", "leave_year"}:
            role = "Outcome Variable"
        elif col in BINARY_SERVICE or col == "mean_service_typicality_filled":
            role = "Service/Treatment Variable"
        elif col in {"gdp_gap_ratio", "jewish_population_log", "passport_strength_score", "antisemitism_score"}:
            role = "Core Predictor"
        elif col in {"age_at_aliyah", "gender", "family_type", "profession_bucket", "implied_employability_score", "aliyah_year", "inflation_pct_at_aliyah", "unemployment_pct_at_aliyah"}:
            role = "Important Control Variable"
        else:
            role = "Review"
        rows.append(
            {
                "feature": col,
                "presentation_label": LABELS.get(col, col),
                "feature_role": role,
                "used_for_psm": col in {"aliyah_year", "age_at_aliyah", "gender", "family_type", "profession_bucket", "implied_employability_score", "gdp_gap_ratio", "jewish_population_log", "passport_strength_score", "antisemitism_score", "inflation_pct_at_aliyah", "unemployment_pct_at_aliyah"},
                "used_for_hazard": col not in {"left_israel_original", "leave_year"},
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT_ROLES, index=False)
    return out


def draw_text(draw, xy, text, fnt, fill=(28, 38, 44)):
    draw.text(xy, text, font=fnt, fill=fill)


def render_distributions(df: pd.DataFrame) -> None:
    width, height = 2400, 1700
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title = font(42, True)
    sub = font(22)
    label_font = font(20, True)
    small = font(16)
    draw_text(draw, (60, 42), "Continuous Feature Distributions", title)
    draw_text(draw, (60, 98), "All values are z-score standardized in the model-ready dataset.", sub, (76, 92, 102))

    cols = 3
    rows = 3
    plot_w, plot_h = 680, 390
    x_gap, y_gap = 70, 90
    start_x, start_y = 90, 175
    for idx, feature in enumerate(CONTINUOUS):
        r, c = divmod(idx, cols)
        x0 = start_x + c * (plot_w + x_gap)
        y0 = start_y + r * (plot_h + y_gap)
        x = pd.to_numeric(df[feature], errors="coerce").dropna().clip(-4, 4)
        counts, bins = np.histogram(x.to_numpy(), bins=34, range=(-4, 4))
        max_count = max(counts.max(), 1)
        draw.rectangle((x0, y0, x0 + plot_w, y0 + plot_h), outline=(210, 218, 224), width=2)
        for bi, count in enumerate(counts):
            bw = plot_w / len(counts)
            bar_h = int((count / max_count) * (plot_h - 74))
            bx0 = x0 + int(bi * bw)
            bx1 = x0 + int((bi + 1) * bw) - 2
            by1 = y0 + plot_h - 42
            by0 = by1 - bar_h
            draw.rectangle((bx0, by0, bx1, by1), fill=(68, 126, 166))
        draw.line((x0 + plot_w // 2, y0 + 54, x0 + plot_w // 2, y0 + plot_h - 42), fill=(185, 76, 80), width=3)
        draw_text(draw, (x0 + 16, y0 + 14), LABELS[feature], label_font)
        draw_text(draw, (x0 + 16, y0 + plot_h - 32), "-4", small, (76, 92, 102))
        draw_text(draw, (x0 + plot_w // 2 - 8, y0 + plot_h - 32), "0", small, (76, 92, 102))
        draw_text(draw, (x0 + plot_w - 38, y0 + plot_h - 32), "+4", small, (76, 92, 102))
    img.save(FIG_DIR / "continuous_feature_distributions.png", quality=96)


def render_normalization(summary: pd.DataFrame) -> None:
    data = summary[summary["feature"].isin(CONTINUOUS)].copy()
    width, height = 2300, 1350
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title = font(42, True)
    sub = font(22)
    label = font(18, True)
    small = font(16)
    draw_text(draw, (60, 40), "Normalization Validation", title)
    draw_text(draw, (60, 96), "Original features varied in scale; after z-score normalization, means are ~0 and standard deviations are ~1.", sub, (76, 92, 102))

    left_x, right_x = 430, 1430
    top = 190
    row_h = 92
    max_mean = max(abs(data["original_mean"]).max(), 1)
    max_std = max(data["original_std"].max(), 1)
    draw_text(draw, (left_x, 145), "Before normalization", label)
    draw_text(draw, (right_x, 145), "After normalization", label)
    for idx, row in enumerate(data.itertuples(index=False)):
        y = top + idx * row_h
        for li, line in enumerate(wrap(LABELS[row.feature], 20)):
            draw_text(draw, (60, y + li * 21), line, label)
        om = abs(row.original_mean) / max_mean * 360
        os = row.original_std / max_std * 360
        draw.rectangle((left_x, y + 3, left_x + om, y + 27), fill=(217, 144, 88))
        draw.rectangle((left_x, y + 38, left_x + os, y + 62), fill=(68, 126, 166))
        draw_text(draw, (left_x + 380, y + 1), f"mean {row.original_mean:.2f}", small)
        draw_text(draw, (left_x + 380, y + 36), f"std {row.original_std:.2f}", small)
        nm = min(abs(row.normalized_mean) * 5000, 360)
        ns = row.normalized_std / 1.2 * 360
        draw.rectangle((right_x, y + 3, right_x + nm, y + 27), fill=(217, 144, 88))
        draw.rectangle((right_x, y + 38, right_x + ns, y + 62), fill=(68, 126, 166))
        draw_text(draw, (right_x + 380, y + 1), f"mean {row.normalized_mean:.2e}", small)
        draw_text(draw, (right_x + 380, y + 36), f"std {row.normalized_std:.2f}", small)
    draw.rectangle((60, height - 104, 84, height - 80), fill=(217, 144, 88))
    draw_text(draw, (96, height - 108), "Mean", small)
    draw.rectangle((180, height - 104, 204, height - 80), fill=(68, 126, 166))
    draw_text(draw, (216, height - 108), "Standard deviation", small)
    img.save(FIG_DIR / "normalization_before_after.png", quality=96)


def render_category_breakdown(roles: pd.DataFrame) -> None:
    counts = roles["feature_role"].value_counts().reindex(
        ["Core Predictor", "Important Control Variable", "Service/Treatment Variable", "Outcome Variable"],
        fill_value=0,
    )
    width, height = 1600, 1000
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title = font(40, True)
    label = font(24, True)
    small = font(20)
    draw_text(draw, (60, 44), "Feature Category Breakdown", title)
    draw_text(draw, (60, 96), "Model-ready columns by analytic role.", small, (76, 92, 102))
    colors = [(59, 122, 87), (68, 126, 166), (217, 144, 88), (178, 58, 72)]
    max_count = max(counts.max(), 1)
    for idx, (role, count) in enumerate(counts.items()):
        y = 190 + idx * 165
        draw_text(draw, (80, y + 22), role, label)
        bar_w = int(count / max_count * 830)
        draw.rectangle((560, y + 18, 560 + bar_w, y + 72), fill=colors[idx])
        draw_text(draw, (560 + bar_w + 24, y + 28), str(int(count)), label)
    img.save(FIG_DIR / "feature_category_breakdown.png", quality=96)


def missing_color(pct: float) -> tuple[int, int, int]:
    pct = max(0.0, min(100.0, pct))
    t = pct / 100.0
    return (int(246 * (1 - t) + 178 * t), int(248 * (1 - t) + 58 * t), int(249 * (1 - t) + 72 * t))


def render_missingness_heatmap(df: pd.DataFrame) -> None:
    years = sorted(df["aliyah_year"].dropna().unique())
    features = list(df.columns)
    width, height = 2300, 1500
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title = font(42, True)
    sub = font(22)
    label = font(15, True)
    tiny = font(12)
    draw_text(draw, (54, 36), "Missingness Heatmap by Aliyah Year", title)
    draw_text(draw, (54, 92), "Color shows percent missing within each Aliyah year cohort.", sub, (76, 92, 102))
    left, top = 430, 160
    cell_w = 47
    cell_h = 43
    for yi, year in enumerate(years):
        x = left + yi * cell_w
        draw_text(draw, (x + 2, top - 34), str(int(year))[-2:], tiny, (54, 68, 78))
    for fi, feature in enumerate(features):
        y = top + fi * cell_h
        draw_text(draw, (40, y + 10), LABELS.get(feature, feature), label, (34, 45, 52))
        for yi, year in enumerate(years):
            subset = df[df["aliyah_year"].eq(year)]
            pct = subset[feature].isna().mean() * 100
            x = left + yi * cell_w
            draw.rectangle((x, y, x + cell_w - 2, y + cell_h - 2), fill=missing_color(pct), outline=(255, 255, 255))
    legend_x = left + len(years) * cell_w + 60
    legend_y = top
    draw_text(draw, (legend_x, legend_y - 34), "% missing", label)
    for i, pct in enumerate(np.linspace(0, 100, 120)):
        draw.rectangle((legend_x, legend_y + i * 4, legend_x + 34, legend_y + i * 4 + 4), fill=missing_color(float(pct)))
    for lab, pct in [("0", 0), ("25", 25), ("50", 50), ("75", 75), ("100", 100)]:
        y = legend_y + int(pct / 100 * 480)
        draw_text(draw, (legend_x + 46, y - 8), lab, tiny)
    img.save(FIG_DIR / "missingness_heatmap.png", quality=96)


def write_normalization_report(summary: pd.DataFrame) -> None:
    ok_mean = bool(np.allclose(summary["normalized_mean"], 0, atol=1e-10))
    ok_std = bool(np.allclose(summary["normalized_std"], 1, atol=1e-10))
    md = f"""# Normalization Validation Report

Generated: {datetime.now().isoformat(timespec="seconds")}

Source table: `normalization_summary.csv`

Figure: `outputs/figures/pre_modeling/normalization_before_after.png`

## Validation Result

- Normalized means approximately zero: `{ok_mean}`
- Normalized standard deviations approximately one: `{ok_std}`

## Why Normalization Was Performed

Continuous covariates entered the model-ready dataset on very different original scales: years, GDP ratios, passport-strength scores, antisemitism scores, and log community-size measures. Z-score normalization places these features on comparable scales and improves interpretability and numerical stability for downstream propensity score and hazard modeling.

## Why Only Continuous Variables Were Normalized

Z-score normalization is meaningful for continuous variables. It is not appropriate for categorical variables such as gender, family type, and profession group, which require categorical encoding in the modeling step.

## Why Binary Variables Were Left Unchanged

Binary service-use flags already represent interpretable 0/1 treatment exposure. Normalizing them would make coefficients less intuitive and would obscure treatment interpretation.
"""
    OUT_NORM_REPORT.write_text(md, encoding="utf-8")


def survival_audit(df: pd.DataFrame) -> None:
    event = pd.to_numeric(df["left_israel_original"], errors="coerce")
    leave = pd.to_numeric(df["leave_year"], errors="coerce")
    aliyah = pd.to_numeric(df["aliyah_year"], errors="coerce")
    event_values = sorted(event.dropna().unique().tolist())
    invalid_event = int((~event.isin([0, 1])).sum())
    event_missing = int(event.isna().sum())
    event_with_missing_leave = int(((event == 1) & leave.isna()).sum())
    non_event_with_leave = int(((event == 0) & leave.notna()).sum())
    observed_duration = leave - aliyah
    negative_event_duration = int(((event == 1) & (observed_duration < 0)).sum())
    zero_event_duration = int(((event == 1) & (observed_duration == 0)).sum())
    impossible_leave_before_aliyah = int((leave.notna() & (leave < aliyah)).sum())
    post_2022_leave_year = int((leave.notna() & (leave > 2022)).sum())

    source_ids = pd.read_csv(NORMALIZED_SOURCE, usecols=["immigrant_id"])
    duplicate_ids = int(source_ids["immigrant_id"].duplicated().sum())
    unique_ids = int(source_ids["immigrant_id"].nunique())

    censored_duration = 2022 - aliyah
    negative_censored_duration = int(((event == 0) & (censored_duration < 0)).sum())

    structurally_valid = (
        invalid_event == 0
        and event_missing == 0
        and event_with_missing_leave == 0
        and negative_event_duration == 0
        and impossible_leave_before_aliyah == 0
        and duplicate_ids == 0
        and negative_censored_duration == 0
    )
    horizon_ready = post_2022_leave_year == 0
    md = f"""# Survival Readiness Report

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset inspected: `{DATASET.name}`

No hazard model was run.

## Survival Fields

- Event variable: `left_israel_original`
- Censoring indicator: `left_israel_original == 0`
- Observed leave year: `leave_year`
- Time origin: `aliyah_year`
- Survival time variable: not stored explicitly; derive as `leave_year - aliyah_year` for events and `2022 - aliyah_year` for censored observations.

## Validation

| Check | Value |
| --- | ---: |
| Event values observed | `{event_values}` |
| Invalid event values | {invalid_event:,} |
| Missing event values | {event_missing:,} |
| Event rows with missing leave year | {event_with_missing_leave:,} |
| Non-event rows with non-missing leave year | {non_event_with_leave:,} |
| Negative event survival times | {negative_event_duration:,} |
| Zero-year event durations | {zero_event_duration:,} |
| Impossible leave years (`leave_year < aliyah_year`) | {impossible_leave_before_aliyah:,} |
| Event leave years after 2022 requiring follow-up-horizon decision | {post_2022_leave_year:,} |
| Negative censored durations using 2022 censoring | {negative_censored_duration:,} |
| Upstream unique immigrant IDs | {unique_ids:,} |
| Upstream duplicate immigrant IDs | {duplicate_ids:,} |

## Readiness Conclusion

Structurally survival-valid: `{structurally_valid}`

Ready for hazard modeling without additional follow-up-horizon decision: `{horizon_ready}`

## Recommendation

Before hazard modeling, create an explicit modeling field such as `survival_duration_years` and decide the follow-up horizon. If the thesis follow-up is administratively censored at 2022, departures in 2023-2025 should be recoded as censored at 2022. If observed follow-up is allowed through 2025, derive event durations using the observed `leave_year`.
"""
    OUT_SURVIVAL.write_text(md, encoding="utf-8")


def final_assessment(missing: pd.DataFrame, dist: pd.DataFrame) -> None:
    caution = missing[(missing["missing_pct"] > 5) & ~missing["feature"].eq("leave_year")]["feature"].tolist()
    skewed = dist[dist["skewness"].abs() > 1]["feature"].tolist()
    md = f"""# Pre-Modeling Assessment

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset: `{DATASET.name}`

No Propensity Score Modeling or Hazard Modeling was run.

## 1. Is the dataset ready for Propensity Score Modeling?

Yes, with preprocessing. The dataset contains approved covariates and treatment-related fields only, but categorical variables still require encoding and missing continuous values require an explicit handling plan.

## 2. Is the dataset ready for Hazard Modeling?

Not fully yet. The event indicator and leave year are present, but `survival_duration_years` must be derived and the follow-up/censoring horizon must be explicitly chosen because some observed departures occur in 2023-2025.

## 3. Which Variables Require Caution?

Missingness caution:

{chr(10).join(f'- `{feature}`' for feature in caution) if caution else '- None above 5% missing'}

Skewness caution:

{chr(10).join(f'- `{feature}`' for feature in skewed) if skewed else '- No continuous variable exceeds |skewness| > 1 after normalization'}

Other caution:

- `implied_employability_score` has substantial missingness.
- `gdp_gap_ratio` has residual missingness and should be handled before modeling.
- `passport_strength_score` has coverage limitations inherited from source availability.
- `aliyah_year`, `inflation_pct_at_aliyah`, and `unemployment_pct_at_aliyah` are conceptually related and should be monitored for collinearity.

## 4. Which Variables Are Strongest Theoretically?

- `gdp_gap_ratio`
- `jewish_population_log`
- `passport_strength_score`
- `antisemitism_score`
- `age_at_aliyah`
- `implied_employability_score`
- standardized service-use indicators
- `mean_service_typicality_filled`

## 5. Remaining Risks Before Modeling

- Missingness handling must be specified.
- Categorical encoding must be performed consistently.
- Survival duration must be derived explicitly for hazard modeling, and departures after 2022 need a censoring/follow-up rule.
- Service flags may be correlated with overall service intensity; avoid adding `num_services_used` to the same primary model unless using it as an alternative specification.
- Macro variables may remain correlated with Aliyah year and should be monitored in model diagnostics.
"""
    OUT_ASSESSMENT.write_text(md, encoding="utf-8")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATASET, low_memory=False)
    overview(df)
    missing = missingness(df)
    dist = distribution_report(df)
    roles = feature_roles(df)

    render_distributions(df)
    norm = pd.read_csv(NORMALIZATION_SUMMARY)
    render_normalization(norm)
    render_category_breakdown(roles)
    render_missingness_heatmap(df)
    write_normalization_report(norm)
    survival_audit(df)
    final_assessment(missing, dist)

    print(f"Wrote {OUT_OVERVIEW.name}")
    print(f"Wrote {OUT_MISSING.name}")
    print(f"Wrote {OUT_DIST.name}")
    print(f"Wrote {OUT_ROLES.name}")
    print(f"Wrote {OUT_NORM_REPORT.name}")
    print(f"Wrote {OUT_SURVIVAL.name}")
    print(f"Wrote {OUT_ASSESSMENT.name}")
    print(f"Wrote figures in {FIG_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
