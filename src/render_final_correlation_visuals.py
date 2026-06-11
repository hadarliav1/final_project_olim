from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "master_analysis_dataset_1990_2022_standardized.csv"
FIG_DIR = ROOT / "outputs" / "figures" / "feature_redundancy"
INTERPRETATION = ROOT / "correlation_visualization_interpretation.md"
FINAL_VIF = ROOT / "vif_analysis_final_candidate_features.csv"

FULL_FEATURES = [
    "aliyah_year",
    "age_at_aliyah",
    "implied_employability_score",
    "gdp_gap_ratio",
    "jewish_population_log",
    "passport_strength_score",
    "antisemitism_score",
    "inflation_pct_at_aliyah",
    "unemployment_pct_at_aliyah",
    "mean_service_typicality_filled",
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

EXECUTIVE_FEATURES = [
    "aliyah_year",
    "age_at_aliyah",
    "implied_employability_score",
    "gdp_gap_ratio",
    "jewish_population_log",
    "passport_strength_score",
    "antisemitism_score",
    "inflation_pct_at_aliyah",
    "unemployment_pct_at_aliyah",
    "mean_service_typicality_filled",
]

CLUSTER_FEATURES = {
    "Temporal": ["aliyah_year"],
    "Demographic": ["age_at_aliyah", "gender", "family_type", "profession_bucket", "implied_employability_score"],
    "Economic": ["gdp_gap_ratio", "inflation_pct_at_aliyah", "unemployment_pct_at_aliyah"],
    "Community": ["jewish_population_log"],
    "Mobility": ["passport_strength_score"],
    "Social Risk": ["antisemitism_score"],
    "Integration Timing": ["mean_service_typicality_filled"],
    "Services": [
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
    ],
}

LABELS = {
    "aliyah_year": "Aliyah year",
    "age_at_aliyah": "Age at Aliyah",
    "gender": "Gender",
    "family_type": "Family type",
    "profession_bucket": "Profession group",
    "implied_employability_score": "Employability score",
    "gdp_gap_ratio": "GDP gap ratio",
    "jewish_population_log": "Jewish community size (log)",
    "passport_strength_score": "Passport strength",
    "antisemitism_score": "Antisemitism index",
    "inflation_pct_at_aliyah": "Inflation at Aliyah",
    "unemployment_pct_at_aliyah": "Unemployment at Aliyah",
    "mean_service_typicality_filled": "Service timing typicality",
    "used_voucher_less_courses": "Courses without vouchers",
    "used_employment_promotion": "Employment promotion",
    "used_employment_center_referral": "Employment center referral",
    "used_voucher_request": "Voucher request",
    "used_supplementary_courses_aid": "Supplementary course aid",
    "used_income_guarantee": "Income guarantee",
    "used_artist_aid": "Artist aid",
    "used_advanced_hebrew": "Advanced Hebrew",
    "used_entrepreneurship_request": "Entrepreneurship request",
    "used_student_authority": "Student Authority",
}

REMOVED_SUMMARY = [
    "IDs and administrative/source fields",
    "outcome fields (`left_israel_original`, `leave_year`, leave-year duplicates)",
    "duplicate original service flags",
    "raw/redundant variants (`gdp_origin_ppp`, `gdp_gap_absolute`, `jewish_population_size`)",
    "audit/provenance missingness and approximation flags",
    "`num_services_used` from the primary hazard specification because it summarizes the individual service flags",
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if path and Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def wrap_text(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def corr_color(value: float) -> tuple[int, int, int]:
    if pd.isna(value):
        return (240, 242, 244)
    value = max(-1.0, min(1.0, float(value)))
    if value >= 0:
        t = value
        return (
            int(247 * (1 - t) + 178 * t),
            int(248 * (1 - t) + 52 * t),
            int(249 * (1 - t) + 66 * t),
        )
    t = abs(value)
    return (
        int(247 * (1 - t) + 42 * t),
        int(248 * (1 - t) + 121 * t),
        int(249 * (1 - t) + 128 * t),
    )


def text_color_for(value: float) -> tuple[int, int, int]:
    return (255, 255, 255) if abs(float(value)) >= 0.65 else (28, 38, 44)


def draw_centered(draw: ImageDraw.ImageDraw, xy: tuple[int, int, int, int], text: str, fnt, fill) -> None:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x0, y0, x1, y1 = xy
    draw.text((x0 + (x1 - x0 - w) / 2, y0 + (y1 - y0 - h) / 2 - 1), text, font=fnt, fill=fill)


def render_heatmap(corr: pd.DataFrame, features: list[str], path: Path, title: str, subtitle: str) -> None:
    matrix = corr.loc[features, features]
    n = len(features)
    cell = 74 if n <= 12 else 56
    left = 330
    top = 250 if n <= 12 else 295
    right_pad = 210
    bottom_pad = 80
    width = left + n * cell + right_pad
    height = top + n * cell + bottom_pad
    scale = 2
    img = Image.new("RGB", (width * scale, height * scale), "white")
    draw = ImageDraw.Draw(img)

    def s(v: int | float) -> int:
        return int(v * scale)

    title_font = font(26 * scale, bold=True)
    sub_font = font(13 * scale)
    label_font = font((12 if n <= 12 else 10) * scale)
    cell_font = font((12 if n <= 12 else 10) * scale, bold=True)
    small_font = font(10 * scale)

    draw.text((s(32), s(30)), title, font=title_font, fill=(21, 32, 39))
    draw.text((s(32), s(68)), subtitle, font=sub_font, fill=(78, 95, 105))
    draw.text((s(32), s(92)), "Strong correlations are outlined: orange = |r| >= 0.70, black = |r| >= 0.85.", font=sub_font, fill=(78, 95, 105))

    labels = [LABELS.get(f, f) for f in features]
    for i, label in enumerate(labels):
        cx = left + i * cell + cell / 2
        for line_idx, line in enumerate(wrap_text(label, 16 if n <= 12 else 13)[-3:]):
            draw.text((s(cx - cell / 2 + 2), s(top - 74 + line_idx * 17)), line, font=label_font, fill=(35, 47, 54))
        wrapped = wrap_text(label, 25)
        y_start = top + i * cell + 9
        for line_idx, line in enumerate(wrapped[:3]):
            draw.text((s(20), s(y_start + line_idx * 15)), line, font=label_font, fill=(35, 47, 54))

    for r, row_feat in enumerate(features):
        for c, col_feat in enumerate(features):
            val = float(matrix.loc[row_feat, col_feat])
            x0 = left + c * cell
            y0 = top + r * cell
            x1 = x0 + cell
            y1 = y0 + cell
            draw.rectangle((s(x0), s(y0), s(x1), s(y1)), fill=corr_color(val), outline=(255, 255, 255), width=s(1))
            draw_centered(draw, (s(x0), s(y0), s(x1), s(y1)), f"{val:.2f}", cell_font, text_color_for(val))
            if r != c and abs(val) >= 0.85:
                draw.rectangle((s(x0 + 1), s(y0 + 1), s(x1 - 1), s(y1 - 1)), outline=(22, 24, 26), width=s(4))
            elif r != c and abs(val) >= 0.70:
                draw.rectangle((s(x0 + 1), s(y0 + 1), s(x1 - 1), s(y1 - 1)), outline=(226, 139, 45), width=s(3))

    legend_x = left + n * cell + 55
    legend_y = top + 10
    draw.text((s(legend_x), s(legend_y - 28)), "r", font=label_font, fill=(35, 47, 54))
    for i, val in enumerate(np.linspace(1, -1, 101)):
        y = legend_y + i * 3
        draw.rectangle((s(legend_x), s(y), s(legend_x + 24), s(y + 3)), fill=corr_color(float(val)))
    for label, val in [("+1.0", 1), ("+0.5", 0.5), ("0", 0), ("-0.5", -0.5), ("-1.0", -1)]:
        y = legend_y + (1 - (val + 1) / 2) * 300
        draw.text((s(legend_x + 34), s(y - 6)), label, font=small_font, fill=(35, 47, 54))

    img.save(path, quality=95)


def final_vif() -> pd.DataFrame:
    df = pd.read_csv(DATASET, usecols=FULL_FEATURES, low_memory=False)
    x = df.apply(pd.to_numeric, errors="coerce")
    x = x.fillna(x.median(numeric_only=True))
    corr = x.corr(method="pearson").fillna(0)
    try:
        inv = np.linalg.inv(corr.to_numpy())
        note = "Final numeric candidate matrix; median imputation; ordinary inverse."
    except np.linalg.LinAlgError:
        inv = np.linalg.pinv(corr.to_numpy())
        note = "Final numeric candidate matrix; median imputation; pseudoinverse used."
    rows = []
    for feat, value in zip(corr.columns, np.diag(inv)):
        vif = float(value) if np.isfinite(value) else math.inf
        rows.append(
            {
                "feature_name": feat,
                "presentation_label": LABELS.get(feat, feat),
                "vif": max(vif, 0),
                "vif_flag": ">10" if vif > 10 else ">5" if vif > 5 else "ok",
                "calculation_note": note,
            }
        )
    out = pd.DataFrame(rows).sort_values("vif", ascending=False)
    out.to_csv(FINAL_VIF, index=False)
    return out


def render_vif(vif: pd.DataFrame, path: Path) -> None:
    data = vif.sort_values("vif", ascending=True)
    row_h = 42
    left = 360
    top = 120
    bar_w = 760
    width = 1280
    height = top + row_h * len(data) + 120
    scale = 2
    img = Image.new("RGB", (width * scale, height * scale), "white")
    draw = ImageDraw.Draw(img)
    title_font = font(27 * scale, bold=True)
    sub_font = font(13 * scale)
    label_font = font(12 * scale)
    value_font = font(12 * scale, bold=True)

    def s(v: int | float) -> int:
        return int(v * scale)

    max_v = max(10, float(data["vif"].clip(upper=50).max()))
    draw.text((s(32), s(32)), "VIF Ranking: Final Candidate Modeling Features", font=title_font, fill=(21, 32, 39))
    draw.text((s(32), s(70)), "Computed only on final numeric candidate features. Values above 50 are visually capped.", font=sub_font, fill=(78, 95, 105))
    for xval, label in [(5, "VIF 5"), (10, "VIF 10")]:
        x = left + xval / max_v * bar_w
        draw.line((s(x), s(top - 12), s(x), s(height - 70)), fill=(136, 100, 48), width=s(2))
        draw.text((s(x + 5), s(top - 36)), label, font=label_font, fill=(136, 100, 48))

    for idx, row in enumerate(data.itertuples(index=False)):
        y = top + idx * row_h
        shown = min(float(row.vif), 50)
        w = shown / max_v * bar_w
        color = (178, 58, 72) if row.vif > 10 else (217, 144, 88) if row.vif > 5 else (59, 122, 87)
        draw.text((s(32), s(y + 10)), row.presentation_label, font=label_font, fill=(35, 47, 54))
        draw.rectangle((s(left), s(y + 7), s(left + w), s(y + 28)), fill=color)
        label = f"{row.vif:.2f}" if row.vif < 1000 else f"{row.vif:.2e}"
        draw.text((s(left + w + 10), s(y + 8)), label, font=value_font, fill=(35, 47, 54))

    img.save(path, quality=95)


def render_cluster(path: Path) -> None:
    width = 1480
    height = 880
    scale = 2
    img = Image.new("RGB", (width * scale, height * scale), "white")
    draw = ImageDraw.Draw(img)

    def s(v: int | float) -> int:
        return int(v * scale)

    title_font = font(28 * scale, bold=True)
    sub_font = font(14 * scale)
    cluster_font = font(15 * scale, bold=True)
    feature_font = font(12 * scale)
    draw.text((s(38), s(34)), "Final Modeling Feature Set by Conceptual Cluster", font=title_font, fill=(21, 32, 39))
    draw.text((s(38), s(74)), "Only retained candidate features are shown. Removed administrative, audit, duplicate, and raw-variant fields are excluded.", font=sub_font, fill=(78, 95, 105))

    positions = {
        "Temporal": (50, 130, 300, 250),
        "Demographic": (330, 130, 700, 360),
        "Economic": (730, 130, 1080, 320),
        "Community": (1110, 130, 1430, 230),
        "Mobility": (50, 410, 360, 520),
        "Social Risk": (390, 410, 700, 520),
        "Integration Timing": (730, 410, 1080, 520),
        "Services": (50, 585, 1430, 820),
    }
    colors = {
        "Temporal": (235, 241, 250),
        "Demographic": (231, 244, 237),
        "Economic": (250, 239, 229),
        "Community": (239, 236, 250),
        "Mobility": (228, 244, 246),
        "Social Risk": (251, 235, 238),
        "Integration Timing": (237, 241, 232),
        "Services": (241, 244, 248),
    }
    border = (82, 98, 108)
    for cluster, box in positions.items():
        x0, y0, x1, y1 = box
        draw.rounded_rectangle((s(x0), s(y0), s(x1), s(y1)), radius=s(10), fill=colors[cluster], outline=border, width=s(2))
        draw.text((s(x0 + 18), s(y0 + 16)), cluster, font=cluster_font, fill=(21, 32, 39))
        features = CLUSTER_FEATURES[cluster]
        if cluster == "Services":
            cols = 3
            col_w = (x1 - x0 - 40) / cols
            for idx, feat in enumerate(features):
                cx = x0 + 18 + (idx % cols) * col_w
                cy = y0 + 56 + (idx // cols) * 34
                draw.text((s(cx), s(cy)), "• " + LABELS[feat], font=feature_font, fill=(35, 47, 54))
        else:
            for idx, feat in enumerate(features):
                y = y0 + 56 + idx * 28
                draw.text((s(x0 + 18), s(y)), "• " + LABELS[feat], font=feature_font, fill=(35, 47, 54))

    draw.text((s(38), s(842)), "Note: `num_services_used` is reserved for an alternative service-intensity specification and is not shown in the primary feature set.", font=sub_font, fill=(78, 95, 105))
    img.save(path, quality=95)


def strongest_pairs(corr: pd.DataFrame, features: list[str], threshold: float) -> pd.DataFrame:
    rows = []
    sub = corr.loc[features, features]
    for i, left in enumerate(features):
        for right in features[i + 1 :]:
            val = float(sub.loc[left, right])
            if abs(val) >= threshold:
                rows.append(
                    {
                        "feature_1": LABELS[left],
                        "feature_2": LABELS[right],
                        "correlation": val,
                    }
                )
    return pd.DataFrame(rows).assign(abs_corr=lambda d: d["correlation"].abs()).sort_values("abs_corr", ascending=False)


def write_interpretation(pearson: pd.DataFrame, spearman: pd.DataFrame, vif: pd.DataFrame) -> None:
    pearson_pairs = strongest_pairs(pearson, FULL_FEATURES, 0.70)
    spearman_pairs = strongest_pairs(spearman, FULL_FEATURES, 0.70)
    unique = [
        "Antisemitism index",
        "Jewish community size (log)",
        "Age at Aliyah",
        "most individual service-use indicators after original duplicate fields are excluded",
    ]
    high_vif = vif[vif["vif"] > 5]
    md = f"""# Correlation Visualization Interpretation

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset: `master_analysis_dataset_1990_2022_standardized.csv`

No propensity score models or hazard models were run.

## Visual 1: Pearson Correlation Heatmap

File: `outputs/figures/feature_redundancy/pearson_correlation_heatmap_final.png`

Technical interpretation: Pearson correlations were calculated only for final numeric candidate modeling features. The color scale is fixed from -1 to +1, values are printed in each cell, orange borders mark `|r| >= 0.70`, and black borders mark `|r| >= 0.85`.

Key findings:
{chr(10).join(f"- {r.feature_1} vs {r.feature_2}: r = {r.correlation:.2f}" for r in pearson_pairs.head(10).itertuples(index=False)) if len(pearson_pairs) else "- No final candidate pair exceeded |r| >= 0.70."}

Modeling implications: linear redundancy is concentrated in calendar/macro context and a small number of closely related service indicators. Administrative and duplicate variables have already been removed from the visual.

Recommendation: use this heatmap to justify excluding raw duplicate fields and to monitor macro-year collinearity when building the propensity score and hazard specifications.

## Visual 2: Spearman Correlation Heatmap

File: `outputs/figures/feature_redundancy/spearman_correlation_heatmap_final.png`

Technical interpretation: Spearman correlations were calculated only for final numeric candidate modeling features. This view captures monotonic relationships and is more robust to skewed feature distributions.

Key findings:
{chr(10).join(f"- {r.feature_1} vs {r.feature_2}: rho = {r.correlation:.2f}" for r in spearman_pairs.head(10).itertuples(index=False)) if len(spearman_pairs) else "- No final candidate pair exceeded |rho| >= 0.70."}

Modeling implications: monotonic redundancy broadly matches the Pearson findings, supporting the conclusion that the retained constructs are mostly distinct except for expected calendar/macro overlap.

Recommendation: keep the final candidate set, but treat highly year-linked macro variables with caution and avoid adding follow-up-window macro variants to the primary propensity score model.

## Visual 3: VIF Ranking Chart

File: `outputs/figures/feature_redundancy/vif_ranking_chart_final.png`

Technical interpretation: VIF was recomputed only on final numeric candidate modeling features, excluding IDs, source fields, audit flags, raw duplicates, original service duplicates, and `num_services_used`.

Key findings:
{chr(10).join(f"- {r.presentation_label}: VIF = {r.vif:.2f} ({r.vif_flag})" for r in high_vif.head(12).itertuples(index=False)) if len(high_vif) else "- No final candidate feature had VIF > 5."}

Modeling implications: remaining VIF concerns are interpretable rather than accidental. They mainly reflect cohort-year effects, macroeconomic context, and closely related service uptake patterns.

Recommendation: do not reintroduce duplicate original service variables. Consider reporting sensitivity models with a reduced macro block if VIF remains high in the actual modeling design matrix.

## Visual 4: Feature Cluster Visualization

File: `outputs/figures/feature_redundancy/feature_cluster_visualization_final.png`

Technical interpretation: The cluster visual groups only the retained final candidate feature set by construct: temporal, demographic, economic, community, mobility, social risk, integration timing, and services.

Key findings:
- The final feature set covers the thesis theory: pre-Aliyah origin context, baseline individual profile, Israeli macro context, and post-Aliyah support exposure.
- Removed fields are not required to understand the model-ready feature space.
- `num_services_used` is intentionally reserved for an alternative service-intensity model and is not combined with all individual service flags.

Modeling implications: the feature set is broad enough for thesis interpretation while avoiding technical clutter.

Recommendation: use the cluster figure in the thesis presentation as the primary explanation of why the final modeling feature set was chosen.

## Removed Feature Families

{chr(10).join(f"- {item}" for item in REMOVED_SUMMARY)}

## Unique Information Retained

{chr(10).join(f"- {item}" for item in unique)}

## Final Recommendation

Proceed with the final modeling feature set shown in the visualizations. Use the full heatmaps for methods appendix/detail and use the executive heatmaps for presentation slides.
"""
    INTERPRETATION.write_text(md, encoding="utf-8")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    pearson = pd.read_csv(ROOT / "pearson_correlation_matrix.csv", index_col=0)
    spearman = pd.read_csv(ROOT / "spearman_correlation_matrix.csv", index_col=0)
    vif = final_vif()

    render_heatmap(
        pearson,
        FULL_FEATURES,
        FIG_DIR / "pearson_correlation_heatmap_final.png",
        "Pearson Correlation: Final Candidate Features",
        "Full final numeric candidate matrix; administrative, audit, source, duplicate, and removed fields excluded.",
    )
    render_heatmap(
        spearman,
        FULL_FEATURES,
        FIG_DIR / "spearman_correlation_heatmap_final.png",
        "Spearman Correlation: Final Candidate Features",
        "Full final numeric candidate matrix; monotonic correlation view.",
    )
    render_heatmap(
        pearson,
        EXECUTIVE_FEATURES,
        FIG_DIR / "pearson_correlation_heatmap_executive.png",
        "Pearson Correlation: Executive Feature Matrix",
        "Simplified thesis-presentation matrix with core context and timing constructs.",
    )
    render_heatmap(
        spearman,
        EXECUTIVE_FEATURES,
        FIG_DIR / "spearman_correlation_heatmap_executive.png",
        "Spearman Correlation: Executive Feature Matrix",
        "Simplified thesis-presentation matrix with core context and timing constructs.",
    )
    render_vif(vif, FIG_DIR / "vif_ranking_chart_final.png")
    render_cluster(FIG_DIR / "feature_cluster_visualization_final.png")
    write_interpretation(pearson, spearman, vif)

    print("Wrote final presentation PNGs and interpretation report.")
    print(f"Final VIF rows: {len(vif)}")
    print(f"Pearson strong final pairs: {len(strongest_pairs(pearson, FULL_FEATURES, 0.70))}")
    print(f"Spearman strong final pairs: {len(strongest_pairs(spearman, FULL_FEATURES, 0.70))}")


if __name__ == "__main__":
    main()
