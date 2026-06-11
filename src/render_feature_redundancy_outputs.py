from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "outputs" / "figures" / "feature_redundancy"


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def short(text: str, n: int = 28) -> str:
    return text if len(text) <= n else text[: n - 1] + "."


def corr_color(value: float) -> str:
    if pd.isna(value):
        return "#f3f4f6"
    value = max(-1.0, min(1.0, float(value)))
    if value >= 0:
        t = value
        r = int(245 * (1 - t) + 178 * t)
        g = int(247 * (1 - t) + 58 * t)
        b = int(250 * (1 - t) + 72 * t)
    else:
        t = abs(value)
        r = int(245 * (1 - t) + 54 * t)
        g = int(247 * (1 - t) + 122 * t)
        b = int(250 * (1 - t) + 87 * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def write_corr_heatmap(corr: pd.DataFrame, path: Path, title: str) -> None:
    labels = list(corr.columns)
    cell = 11
    left = 260
    top = 260
    width = left + cell * len(labels) + 150
    height = top + cell * len(labels) + 70
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{left}" y="36" font-family="Arial, sans-serif" font-size="24" font-weight="700" fill="#172026">{esc(title)}</text>',
        f'<text x="{left}" y="62" font-family="Arial, sans-serif" font-size="12" fill="#52616b">Full numeric feature correlation matrix. Red = positive, green = negative.</text>',
    ]
    for i, label in enumerate(labels):
        x = left + i * cell + cell / 2
        y = top - 8
        parts.append(f'<text x="{x}" y="{y}" transform="rotate(-60 {x} {y})" font-family="Arial, sans-serif" font-size="8" fill="#2f3a40">{esc(short(label, 24))}</text>')
        parts.append(f'<text x="{left - 8}" y="{top + i * cell + cell * .72}" text-anchor="end" font-family="Arial, sans-serif" font-size="8" fill="#2f3a40">{esc(short(label, 32))}</text>')
    arr = corr.to_numpy()
    for r in range(arr.shape[0]):
        for c in range(arr.shape[1]):
            parts.append(
                f'<rect x="{left + c * cell}" y="{top + r * cell}" width="{cell}" height="{cell}" fill="{corr_color(arr[r, c])}"/>'
            )
    legend_x = left + cell * len(labels) + 35
    legend_y = top
    legend_vals = [1, 0.5, 0, -0.5, -1]
    for idx, val in enumerate(np.linspace(1, -1, 81)):
        parts.append(f'<rect x="{legend_x}" y="{legend_y + idx * 3}" width="18" height="3" fill="{corr_color(val)}"/>')
    for val in legend_vals:
        y = legend_y + (1 - (val + 1) / 2) * 240
        parts.append(f'<text x="{legend_x + 26}" y="{y + 4}" font-family="Arial, sans-serif" font-size="10" fill="#2f3a40">{val:g}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def write_vif_chart(vif: pd.DataFrame, path: Path) -> None:
    data = vif.replace([np.inf, -np.inf], np.nan).dropna(subset=["vif"]).sort_values("vif", ascending=False).head(30)
    values = data["vif"].clip(upper=50)
    max_v = max(10, float(values.max()))
    row_h = 24
    left = 330
    top = 80
    bar_w = 560
    width = 980
    height = top + row_h * len(data) + 80
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="36" y="36" font-family="Arial, sans-serif" font-size="24" font-weight="700" fill="#172026">VIF Ranking Chart</text>',
        '<text x="36" y="58" font-family="Arial, sans-serif" font-size="12" fill="#52616b">Top candidate explanatory features. Values above 50 are visually capped for readability.</text>',
    ]
    for xval, label in [(5, "VIF 5"), (10, "VIF 10")]:
        x = left + xval / max_v * bar_w
        parts.append(f'<line x1="{x}" x2="{x}" y1="{top - 14}" y2="{height - 55}" stroke="#8a6d3b" stroke-dasharray="4,4"/>')
        parts.append(f'<text x="{x + 4}" y="{top - 20}" font-family="Arial, sans-serif" font-size="10" fill="#8a6d3b">{label}</text>')
    for idx, row in enumerate(data.itertuples(index=False)):
        y = top + idx * row_h
        raw_v = float(row.vif)
        shown_v = min(raw_v, 50)
        w = shown_v / max_v * bar_w
        color = "#b23a48" if raw_v > 10 else "#d99058" if raw_v > 5 else "#3b7a57"
        parts.append(f'<text x="{left - 12}" y="{y + 15}" text-anchor="end" font-family="Arial, sans-serif" font-size="10" fill="#2f3a40">{esc(short(row.feature_name, 42))}</text>')
        parts.append(f'<rect x="{left}" y="{y + 3}" width="{w}" height="15" rx="2" fill="{color}"/>')
        label = f"{raw_v:.2f}" if raw_v < 1000 else f"{raw_v:.2e}"
        parts.append(f'<text x="{left + w + 6}" y="{y + 15}" font-family="Arial, sans-serif" font-size="10" fill="#2f3a40">{label}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def write_cluster_chart(clusters: pd.DataFrame, path: Path) -> None:
    counts = clusters.groupby(["conceptual_cluster", "modeling_decision"]).size().unstack(fill_value=0)
    order = ["KEEP", "KEEP_WITH_CAUTION", "SUPPLEMENTARY", "REMOVE_FROM_MODELING"]
    colors = {
        "KEEP": "#3b7a57",
        "KEEP_WITH_CAUTION": "#d99058",
        "SUPPLEMENTARY": "#6f88a8",
        "REMOVE_FROM_MODELING": "#b23a48",
    }
    for col in order:
        if col not in counts:
            counts[col] = 0
    counts = counts[order].sort_index()
    row_h = 34
    left = 230
    top = 86
    bar_w = 560
    max_total = max(1, int(counts.sum(axis=1).max()))
    width = 940
    height = top + row_h * len(counts) + 120
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="36" y="36" font-family="Arial, sans-serif" font-size="24" font-weight="700" fill="#172026">Feature Clusters by Modeling Decision</text>',
        '<text x="36" y="58" font-family="Arial, sans-serif" font-size="12" fill="#52616b">Conceptual feature groups and recommended modeling use.</text>',
    ]
    legend_x = left
    for idx, key in enumerate(order):
        x = legend_x + idx * 165
        parts.append(f'<rect x="{x}" y="{height - 42}" width="12" height="12" fill="{colors[key]}"/>')
        parts.append(f'<text x="{x + 18}" y="{height - 32}" font-family="Arial, sans-serif" font-size="10" fill="#2f3a40">{key}</text>')
    for ridx, (cluster, row) in enumerate(counts.iterrows()):
        y = top + ridx * row_h
        parts.append(f'<text x="{left - 14}" y="{y + 18}" text-anchor="end" font-family="Arial, sans-serif" font-size="12" fill="#2f3a40">{esc(cluster)}</text>')
        cursor = left
        total = int(row.sum())
        for key in order:
            value = int(row[key])
            if value == 0:
                continue
            w = value / max_total * bar_w
            parts.append(f'<rect x="{cursor}" y="{y + 5}" width="{w}" height="18" fill="{colors[key]}"/>')
            if w > 18:
                parts.append(f'<text x="{cursor + w / 2}" y="{y + 18}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#ffffff">{value}</text>')
            cursor += w
        parts.append(f'<text x="{left + bar_w + 10}" y="{y + 18}" font-family="Arial, sans-serif" font-size="10" fill="#52616b">{total}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def write_reports(inventory, high_corr, vif, decisions) -> None:
    high85 = high_corr[high_corr["correlation"].abs() >= 0.85]
    high70 = high_corr[high_corr["correlation"].abs() >= 0.70]
    counts = decisions["redundancy_decision"].value_counts()
    remove = decisions[decisions["redundancy_decision"] == "REMOVE_FROM_MODELING"]
    caution = decisions[decisions["redundancy_decision"] == "KEEP_WITH_CAUTION"]
    supp = decisions[decisions["redundancy_decision"] == "SUPPLEMENTARY"]
    top_pairs = high_corr.assign(abs_corr=high_corr["correlation"].abs()).sort_values("abs_corr", ascending=False).head(20)
    top_vif = vif.sort_values("vif", ascending=False).head(20)

    redundancy_md = f"""# Feature Redundancy Assessment

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset: `master_analysis_dataset_1990_2022_standardized.csv`

No propensity score models or hazard models were run.

## Feature Space Summary

- Total columns reviewed: `{len(inventory):,}`
- Numeric nonconstant columns in correlation matrices: `{pd.read_csv(ROOT / 'pearson_correlation_matrix.csv', index_col=0).shape[0]:,}`
- High-correlation pairs with `|r| >= 0.70`: `{len(high70):,}`
- High-correlation pairs with `|r| >= 0.85`: `{len(high85):,}`
- Candidate features with VIF `> 5`: `{int((vif['vif'] > 5).sum()):,}`
- Candidate features with VIF `> 10`: `{int((vif['vif'] > 10).sum()):,}`

## Redundancy Decisions

| Decision | Count |
| --- | ---: |
| KEEP | {int(counts.get('KEEP', 0)):,} |
| KEEP_WITH_CAUTION | {int(counts.get('KEEP_WITH_CAUTION', 0)):,} |
| SUPPLEMENTARY | {int(counts.get('SUPPLEMENTARY', 0)):,} |
| REMOVE_FROM_MODELING | {int(counts.get('REMOVE_FROM_MODELING', 0)):,} |

## Most Important Redundancy Findings

{chr(10).join(f"- `{r.feature_1}` and `{r.feature_2}`: {r.method} r = {r.correlation:.3f}. {r.interpretation}" for r in top_pairs.itertuples(index=False))}

## Top VIF Diagnostics

{chr(10).join(f"- `{r.feature_name}`: VIF = {r.vif:.2e}, flag `{r.vif_flag}`" for r in top_vif.itertuples(index=False))}

## Features Recommended For Removal From Modeling

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in remove.itertuples(index=False)) or "- None"}

## Features To Keep With Caution

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in caution.itertuples(index=False)) or "- None"}

## Supplementary Features

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in supp.itertuples(index=False)) or "- None"}

## Executive Summary

1. Redundant features: duplicate original/standardized service flags, Aliyah-year duplicates, raw/log Jewish community size variants, GDP level/gap variants, service count variants, and overlapping macro-window features.
2. Unique information: `gdp_gap_ratio`, `jewish_population_log`, `passport_strength_score`, `antisemitism_score`, baseline demographics, employability score, service-use indicators, and `mean_service_typicality_filled`.
3. Features to remove: administrative/source fields, ID fields, outcome fields when modeling predictors, duplicate code/description fields, and redundant raw variants.
4. Features that should definitely remain: core pre-Aliyah context features, baseline demographics, employability score, and standardized post-Aliyah service-use variables.
5. Final thesis feature set: use the recommendations in `final_modeling_feature_set.md`.
"""
    (ROOT / "feature_redundancy_assessment.md").write_text(redundancy_md, encoding="utf-8")

    psm_features = [
        "aliyah_year", "age_at_aliyah", "gender", "family_type", "profession_bucket",
        "implied_employability_score", "gdp_gap_ratio", "jewish_population_log",
        "passport_strength_score", "antisemitism_score", "inflation_pct_at_aliyah",
        "unemployment_pct_at_aliyah",
    ]
    hazard_features = [
        *psm_features, "mean_service_typicality_filled",
        "used_voucher_less_courses", "used_employment_promotion",
        "used_employment_center_referral", "used_voucher_request",
        "used_supplementary_courses_aid", "used_income_guarantee",
        "used_artist_aid", "used_advanced_hebrew",
        "used_entrepreneurship_request", "used_student_authority",
    ]
    dec = decisions.set_index("feature_name")
    def feature_lines(features):
        lines = []
        for feature in features:
            if feature in dec.index:
                row = dec.loc[feature]
                lines.append(f"- `{feature}`: {row['conceptual_cluster']}; {row['justification']}")
        return "\n".join(lines)

    final_md = f"""# Final Modeling Feature Set

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset: `master_analysis_dataset_1990_2022_standardized.csv`

No propensity score or hazard models were run in this phase.

## A. Recommended Features For Propensity Score Modeling

Purpose: estimate service-selection propensity using baseline and pre-treatment covariates.

{feature_lines(psm_features)}

Do not include outcome variables, leave years, post-treatment service intensity, or follow-up-window macro outcomes in the propensity score model.

## B. Recommended Features For Hazard Modeling

Purpose: model departure risk using baseline context plus post-Aliyah service exposure/timing variables.

{feature_lines(hazard_features)}

Use `num_services_used` only as an alternative service-intensity specification. It should not be entered together with all individual service-use flags because it is a direct summary of them.

## Features Excluded From Core Models

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in remove.itertuples(index=False))}

## Supplementary / Sensitivity Features

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in supp.itertuples(index=False))}
"""
    (ROOT / "final_modeling_feature_set.md").write_text(final_md, encoding="utf-8")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    pearson = pd.read_csv(ROOT / "pearson_correlation_matrix.csv", index_col=0)
    spearman = pd.read_csv(ROOT / "spearman_correlation_matrix.csv", index_col=0)
    inventory = pd.read_csv(ROOT / "feature_inventory_for_modeling.csv")
    high_corr = pd.read_csv(ROOT / "high_correlation_pairs.csv")
    vif = pd.read_csv(ROOT / "vif_analysis.csv")
    decisions = pd.read_csv(ROOT / "feature_redundancy_decisions.csv")
    clusters = pd.read_csv(ROOT / "feature_clusters.csv")

    write_corr_heatmap(pearson, FIG_DIR / "pearson_correlation_heatmap.svg", "Pearson Correlation Heatmap")
    write_corr_heatmap(spearman, FIG_DIR / "spearman_correlation_heatmap.svg", "Spearman Correlation Heatmap")
    write_vif_chart(vif, FIG_DIR / "vif_ranking_chart.svg")
    write_cluster_chart(clusters, FIG_DIR / "feature_cluster_visualization.svg")
    write_reports(inventory, high_corr, vif, decisions)
    print("Rendered SVG figures and markdown reports.")


if __name__ == "__main__":
    main()
