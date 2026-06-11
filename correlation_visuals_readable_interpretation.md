# Readable Correlation Visuals Interpretation

Generated: 2026-06-05T10:13:45

No propensity score models or hazard models were run.

## Pearson Correlation Heatmap, Final Appendix Version

File: `outputs/figures/feature_redundancy/pearson_correlation_heatmap_final_readable.png`

What it shows: Pearson correlations among the final numeric candidate modeling features, excluding IDs, administrative fields, source fields, audit flags, duplicates, and removed features.

Key technical findings:
- Aliyah year vs Unemployment: r = -0.89
- Aliyah year vs Inflation: r = -0.81
- Aliyah year vs Passport strength: r = 0.79
- Passport strength vs Unemployment: r = -0.76

Modeling implication: remaining linear collinearity is concentrated in cohort-year and macroeconomic context, not in accidental duplicate fields.

Final recommendation: keep this full matrix as an appendix or methods-detail figure.

## Spearman Correlation Heatmap, Final Appendix Version

File: `outputs/figures/feature_redundancy/spearman_correlation_heatmap_final_readable.png`

What it shows: Spearman rank correlations among the same final candidate features, emphasizing monotonic relationships.

Key technical findings:
- Aliyah year vs Inflation: rho = -0.90
- Aliyah year vs Unemployment: rho = -0.82
- Aliyah year vs Passport strength: rho = 0.80
- Passport strength vs Unemployment: rho = -0.73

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
- Aliyah year: VIF = 10.51 (>10)
- Passport strength: VIF = 5.63 (>5)
- Unemployment at Aliyah: VIF = 5.59 (>5)

Modeling implication: VIF concerns are now limited and interpretable after duplicate and audit variables are removed.

Final recommendation: retain the final feature set, but consider sensitivity models with a reduced macro block if model diagnostics require it.

## Feature Cluster Visualization

File: `outputs/figures/feature_redundancy/feature_cluster_visualization_final_readable.png`

What it shows: retained modeling features grouped into thesis constructs.

Key technical findings: the selected set covers temporal, demographic, economic, community, mobility, social risk, integration timing, and service exposure constructs.

Modeling implication: the final feature set is theoretically complete without relying on removed technical artifacts.

Final recommendation: use this as the primary thesis slide explaining final feature selection.
