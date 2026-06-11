from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "outputs" / "figures" / "feature_redundancy"
REPORT = ROOT / "correlation_visuals_readable_interpretation.md"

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

LABELS = {
    "aliyah_year": "Aliyah year",
    "age_at_aliyah": "Age at Aliyah",
    "gender": "Gender",
    "family_type": "Family type",
    "profession_bucket": "Profession group",
    "implied_employability_score": "Employability",
    "gdp_gap_ratio": "GDP gap",
    "jewish_population_log": "Jewish community",
    "passport_strength_score": "Passport strength",
    "antisemitism_score": "Antisemitism",
    "inflation_pct_at_aliyah": "Inflation",
    "unemployment_pct_at_aliyah": "Unemployment",
    "mean_service_typicality_filled": "Service timing",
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

CLUSTERS = [
    ("Temporal", ["aliyah_year"]),
    ("Demographic", ["age_at_aliyah", "gender", "family_type", "profession_bucket", "implied_employability_score"]),
    ("Economic", ["gdp_gap_ratio", "inflation_pct_at_aliyah", "unemployment_pct_at_aliyah"]),
    ("Community", ["jewish_population_log"]),
    ("Mobility", ["passport_strength_score"]),
    ("Social Risk", ["antisemitism_score"]),
    ("Integration Timing", ["mean_service_typicality_filled"]),
    (
        "Services",
        [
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
    ),
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Helvetica.ttc",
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


def corr_color(value: float) -> tuple[int, int, int]:
    if pd.isna(value):
        return (244, 246, 248)
    value = max(-1.0, min(1.0, float(value)))
    if value >= 0:
        t = value
        return (int(248 * (1 - t) + 183 * t), int(248 * (1 - t) + 50 * t), int(248 * (1 - t) + 60 * t))
    t = abs(value)
    return (int(248 * (1 - t) + 36 * t), int(248 * (1 - t) + 128 * t), int(248 * (1 - t) + 132 * t))


def text_color(value: float) -> tuple[int, int, int]:
    return (255, 255, 255) if abs(float(value)) >= 0.68 else (24, 35, 42)


def draw_multiline_center(draw: ImageDraw.ImageDraw, center_x: int, top_y: int, lines: list[str], fnt, fill, line_gap: int = 4) -> None:
    heights = []
    widths = []
    for line in lines:
        box = draw.textbbox((0, 0), line, font=fnt)
        widths.append(box[2] - box[0])
        heights.append(box[3] - box[1])
    total_h = sum(heights) + line_gap * max(0, len(lines) - 1)
    y = top_y - total_h // 2
    for line, w, h in zip(lines, widths, heights):
        draw.text((center_x - w // 2, y), line, font=fnt, fill=fill)
        y += h + line_gap


def save_all(img: Image.Image, base: Path) -> None:
    img.save(base.with_suffix(".png"), quality=96)
    img.save(base.with_suffix(".pdf"), "PDF", resolution=300.0)
    svg_text = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{img.width}" height="{img.height}" '
        f'viewBox="0 0 {img.width} {img.height}">'
        f'<image href="{base.with_suffix(".png").name}" x="0" y="0" width="{img.width}" height="{img.height}"/>'
        "</svg>"
    )
    base.with_suffix(".svg").write_text(svg_text, encoding="utf-8")


def render_heatmap(corr: pd.DataFrame, features: list[str], base: Path, title: str, subtitle: str, executive: bool) -> None:
    n = len(features)
    cell = 128 if executive else 88
    label_w = 360 if executive else 410
    top = 300 if executive else 370
    right = 270
    bottom = 90
    width = label_w + n * cell + right
    height = top + n * cell + bottom
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title_font = font(34, bold=True)
    subtitle_font = font(18)
    axis_font = font(16 if executive else 14, bold=True)
    y_font = font(17 if executive else 15, bold=True)
    value_font = font(17 if executive else 13, bold=True)
    note_font = font(14)

    draw.text((44, 34), title, font=title_font, fill=(22, 31, 38))
    draw.text((44, 82), subtitle, font=subtitle_font, fill=(72, 88, 98))
    draw.text((44, 112), "Orange border: |r| >= 0.70    Black border: |r| >= 0.85", font=subtitle_font, fill=(72, 88, 98))

    labels = [LABELS[f] for f in features]
    for i, label in enumerate(labels):
        cx = label_w + i * cell + cell // 2
        draw_multiline_center(draw, cx, top - 84, wrap(label, 13 if executive else 11)[:4], axis_font, (34, 45, 52), line_gap=3)
        y_center = top + i * cell + cell // 2
        draw_multiline_center(draw, label_w - 190, y_center, wrap(label, 23), y_font, (34, 45, 52), line_gap=3)

    matrix = corr.loc[features, features]
    for r, row_feat in enumerate(features):
        for c, col_feat in enumerate(features):
            value = float(matrix.loc[row_feat, col_feat])
            x0 = label_w + c * cell
            y0 = top + r * cell
            x1 = x0 + cell
            y1 = y0 + cell
            draw.rectangle((x0, y0, x1, y1), fill=corr_color(value), outline=(255, 255, 255), width=2)
            draw.text(
                (
                    x0 + cell // 2 - draw.textlength(f"{value:.2f}", font=value_font) // 2,
                    y0 + cell // 2 - 10,
                ),
                f"{value:.2f}",
                font=value_font,
                fill=text_color(value),
            )
            if r != c and abs(value) >= 0.85:
                draw.rectangle((x0 + 5, y0 + 5, x1 - 5, y1 - 5), outline=(16, 18, 20), width=5)
            elif r != c and abs(value) >= 0.70:
                draw.rectangle((x0 + 6, y0 + 6, x1 - 6, y1 - 6), outline=(232, 139, 38), width=4)

    legend_x = label_w + n * cell + 75
    legend_y = top + 20
    draw.text((legend_x, legend_y - 36), "Correlation", font=axis_font, fill=(34, 45, 52))
    for idx, value in enumerate(np.linspace(1, -1, 160)):
        y = legend_y + idx * 3
        draw.rectangle((legend_x, y, legend_x + 32, y + 3), fill=corr_color(float(value)))
    for lab, value in [("+1.0", 1), ("+0.5", 0.5), ("0", 0), ("-0.5", -0.5), ("-1.0", -1)]:
        y = legend_y + int((1 - (value + 1) / 2) * 480)
        draw.text((legend_x + 45, y - 8), lab, font=note_font, fill=(34, 45, 52))

    footer = "Presentation matrix" if executive else "Appendix matrix with all final numeric candidates"
    draw.text((44, height - 48), footer, font=note_font, fill=(72, 88, 98))
    save_all(img, base)


def final_vif() -> pd.DataFrame:
    if (ROOT / "vif_analysis_final_candidate_features.csv").exists():
        return pd.read_csv(ROOT / "vif_analysis_final_candidate_features.csv")
    df = pd.read_csv(ROOT / "master_analysis_dataset_1990_2022_standardized.csv", usecols=FULL_FEATURES, low_memory=False)
    x = df.apply(pd.to_numeric, errors="coerce").fillna(df.apply(pd.to_numeric, errors="coerce").median(numeric_only=True))
    corr = x.corr().fillna(0)
    try:
        inv = np.linalg.inv(corr.to_numpy())
        note = "ordinary inverse"
    except np.linalg.LinAlgError:
        inv = np.linalg.pinv(corr.to_numpy())
        note = "pseudoinverse"
    rows = []
    for feat, vif in zip(corr.columns, np.diag(inv)):
        rows.append(
            {
                "feature_name": feat,
                "presentation_label": LABELS[feat],
                "vif": max(float(vif), 0),
                "vif_flag": ">10" if vif > 10 else ">5" if vif > 5 else "ok",
                "calculation_note": note,
            }
        )
    out = pd.DataFrame(rows).sort_values("vif", ascending=False)
    out.to_csv(ROOT / "vif_analysis_final_candidate_features.csv", index=False)
    return out


def render_vif(vif: pd.DataFrame, base: Path) -> None:
    data = vif.sort_values("vif", ascending=True)
    width = 1800
    row_h = 58
    top = 155
    bottom = 110
    left = 460
    bar_w = 950
    height = top + row_h * len(data) + bottom
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title_font = font(38, bold=True)
    subtitle_font = font(20)
    label_font = font(18, bold=True)
    value_font = font(18, bold=True)
    note_font = font(16)
    max_v = max(12, float(data["vif"].clip(upper=15).max()))
    draw.text((54, 36), "VIF Ranking: Final Candidate Features", font=title_font, fill=(22, 31, 38))
    draw.text((54, 88), "Only model-candidate numeric features are included; duplicate/audit/source variables are excluded.", font=subtitle_font, fill=(72, 88, 98))
    for xval, lab in [(5, "VIF = 5"), (10, "VIF = 10")]:
        x = left + xval / max_v * bar_w
        draw.line((x, top - 18, x, height - 80), fill=(126, 93, 42), width=3)
        draw.text((x + 8, top - 48), lab, font=note_font, fill=(126, 93, 42))
    for idx, row in enumerate(data.itertuples(index=False)):
        y = top + idx * row_h
        shown = min(float(row.vif), 15)
        bw = shown / max_v * bar_w
        color = (178, 58, 72) if row.vif > 10 else (217, 144, 88) if row.vif > 5 else (59, 122, 87)
        for li, line in enumerate(wrap(row.presentation_label, 28)[:2]):
            draw.text((54, y + 8 + li * 21), line, font=label_font, fill=(34, 45, 52))
        draw.rectangle((left, y + 13, left + bw, y + 40), fill=color)
        label = f"{row.vif:.2f}"
        draw.text((left + bw + 16, y + 14), label, font=value_font, fill=(34, 45, 52))
    draw.text((54, height - 55), "Bars are visually capped at VIF 15 to keep labels readable; numeric labels show actual VIF.", font=note_font, fill=(72, 88, 98))
    save_all(img, base)


def render_cluster(base: Path) -> None:
    width = 1920
    height = 1080
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title_font = font(40, bold=True)
    subtitle_font = font(22)
    box_font = font(23, bold=True)
    feat_font = font(19)
    note_font = font(18)
    draw.text((60, 42), "Final Modeling Feature Set", font=title_font, fill=(22, 31, 38))
    draw.text((60, 98), "Presentation view: retained variables grouped by thesis construct.", font=subtitle_font, fill=(72, 88, 98))
    boxes = {
        "Temporal": (70, 165, 360, 300),
        "Community": (405, 165, 740, 300),
        "Mobility": (785, 165, 1120, 300),
        "Social Risk": (1165, 165, 1500, 300),
        "Demographic": (70, 360, 610, 660),
        "Economic": (660, 360, 1190, 610),
        "Integration Timing": (1240, 360, 1810, 520),
        "Services": (70, 725, 1810, 1010),
    }
    colors = {
        "Temporal": (236, 242, 250),
        "Demographic": (232, 246, 238),
        "Economic": (252, 242, 232),
        "Community": (241, 237, 250),
        "Mobility": (231, 246, 248),
        "Social Risk": (252, 236, 240),
        "Integration Timing": (240, 244, 234),
        "Services": (242, 245, 249),
    }
    for cluster, features in CLUSTERS:
        x0, y0, x1, y1 = boxes[cluster]
        draw.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=colors[cluster], outline=(84, 98, 108), width=3)
        draw.text((x0 + 24, y0 + 22), cluster, font=box_font, fill=(22, 31, 38))
        if cluster == "Services":
            cols = 3
            col_w = (x1 - x0 - 70) / cols
            for idx, feat in enumerate(features):
                cx = x0 + 28 + (idx % cols) * col_w
                cy = y0 + 74 + (idx // cols) * 49
                for li, line in enumerate(wrap("• " + LABELS[feat], 25)[:2]):
                    draw.text((cx, cy + li * 21), line, font=feat_font, fill=(34, 45, 52))
        else:
            y = y0 + 74
            for feat in features:
                for li, line in enumerate(wrap("• " + LABELS[feat], 30)[:2]):
                    draw.text((x0 + 28, y + li * 21), line, font=feat_font, fill=(34, 45, 52))
                y += 48
    draw.text((70, 1030), "`num_services_used` is reserved for a separate service-intensity sensitivity model.", font=note_font, fill=(72, 88, 98))
    save_all(img, base)


def strong_pairs(corr: pd.DataFrame, features: list[str]) -> list[tuple[str, str, float]]:
    pairs = []
    for i, left in enumerate(features):
        for right in features[i + 1 :]:
            value = float(corr.loc[left, right])
            if abs(value) >= 0.70:
                pairs.append((LABELS[left], LABELS[right], value))
    return sorted(pairs, key=lambda x: abs(x[2]), reverse=True)


def write_report(pearson: pd.DataFrame, spearman: pd.DataFrame, vif: pd.DataFrame) -> None:
    pearson_pairs = strong_pairs(pearson, FULL_FEATURES)
    spearman_pairs = strong_pairs(spearman, FULL_FEATURES)
    md = f"""# Readable Correlation Visuals Interpretation

Generated: {datetime.now().isoformat(timespec="seconds")}

No propensity score models or hazard models were run.

## Pearson Correlation Heatmap, Final Appendix Version

File: `outputs/figures/feature_redundancy/pearson_correlation_heatmap_final_readable.png`

What it shows: Pearson correlations among the final numeric candidate modeling features, excluding IDs, administrative fields, source fields, audit flags, duplicates, and removed features.

Key technical findings:
{chr(10).join(f"- {a} vs {b}: r = {v:.2f}" for a, b, v in pearson_pairs) if pearson_pairs else "- No pair exceeded |r| >= 0.70."}

Modeling implication: remaining linear collinearity is concentrated in cohort-year and macroeconomic context, not in accidental duplicate fields.

Final recommendation: keep this full matrix as an appendix or methods-detail figure.

## Spearman Correlation Heatmap, Final Appendix Version

File: `outputs/figures/feature_redundancy/spearman_correlation_heatmap_final_readable.png`

What it shows: Spearman rank correlations among the same final candidate features, emphasizing monotonic relationships.

Key technical findings:
{chr(10).join(f"- {a} vs {b}: rho = {v:.2f}" for a, b, v in spearman_pairs) if spearman_pairs else "- No pair exceeded |rho| >= 0.70."}

Modeling implication: monotonic redundancy confirms the calendar/macro pattern and supports retaining distinct thesis constructs.

Final recommendation: use alongside Pearson as a robustness view in the thesis appendix.

## Pearson Correlation Heatmap, Executive Version

File: `outputs/figures/feature_redundancy/pearson_correlation_heatmap_executive_readable.png`

What it shows: a simplified presentation matrix focused on core baseline, pre-Aliyah, and macro context features.

Key technical findings: strong correlations remain visible between Aliyah year and inflation/unemployment/passport strength.

Modeling implication: reviewers can see why macro-year collinearity needs caution without being distracted by service indicators.

Final recommendation: use this as the main slide/presentation Pearson heatmap.

## Spearman Correlation Heatmap, Executive Version

File: `outputs/figures/feature_redundancy/spearman_correlation_heatmap_executive_readable.png`

What it shows: the executive matrix using rank correlations.

Key technical findings: the same year-linked pattern appears, showing that the relationship is not just linear-scale noise.

Modeling implication: the executive feature set is interpretable and compact enough for presentation.

Final recommendation: use as a backup or appendix slide if the committee asks about robustness.

## VIF Ranking Chart

File: `outputs/figures/feature_redundancy/vif_ranking_chart_final_readable.png`

What it shows: VIF values recomputed only for final numeric candidate modeling features.

Key technical findings:
{chr(10).join(f"- {r.presentation_label}: VIF = {r.vif:.2f} ({r.vif_flag})" for r in vif[vif['vif'] > 5].itertuples(index=False)) if len(vif[vif['vif'] > 5]) else "- No final candidate feature has VIF > 5."}

Modeling implication: VIF concerns are now limited and interpretable after duplicate and audit variables are removed.

Final recommendation: retain the final feature set, but consider sensitivity models with a reduced macro block if model diagnostics require it.

## Feature Cluster Visualization

File: `outputs/figures/feature_redundancy/feature_cluster_visualization_final_readable.png`

What it shows: retained modeling features grouped into thesis constructs.

Key technical findings: the selected set covers temporal, demographic, economic, community, mobility, social risk, integration timing, and service exposure constructs.

Modeling implication: the final feature set is theoretically complete without relying on removed technical artifacts.

Final recommendation: use this as the primary thesis slide explaining final feature selection.
"""
    REPORT.write_text(md, encoding="utf-8")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    pearson = pd.read_csv(ROOT / "pearson_correlation_matrix.csv", index_col=0)
    spearman = pd.read_csv(ROOT / "spearman_correlation_matrix.csv", index_col=0)
    vif = final_vif()

    render_heatmap(
        pearson,
        FULL_FEATURES,
        FIG_DIR / "pearson_correlation_heatmap_final_readable",
        "Pearson Correlation: Final Candidate Features",
        "Appendix version: all final numeric modeling candidates.",
        executive=False,
    )
    render_heatmap(
        spearman,
        FULL_FEATURES,
        FIG_DIR / "spearman_correlation_heatmap_final_readable",
        "Spearman Correlation: Final Candidate Features",
        "Appendix version: all final numeric modeling candidates.",
        executive=False,
    )
    render_heatmap(
        pearson,
        EXECUTIVE_FEATURES,
        FIG_DIR / "pearson_correlation_heatmap_executive_readable",
        "Pearson Correlation: Executive Matrix",
        "Presentation version: core final modeling constructs only.",
        executive=True,
    )
    render_heatmap(
        spearman,
        EXECUTIVE_FEATURES,
        FIG_DIR / "spearman_correlation_heatmap_executive_readable",
        "Spearman Correlation: Executive Matrix",
        "Presentation version: core final modeling constructs only.",
        executive=True,
    )
    render_vif(vif, FIG_DIR / "vif_ranking_chart_final_readable")
    render_cluster(FIG_DIR / "feature_cluster_visualization_final_readable")
    write_report(pearson, spearman, vif)
    print("Rendered readable PNG/PDF/SVG visuals and interpretation report.")


if __name__ == "__main__":
    main()
