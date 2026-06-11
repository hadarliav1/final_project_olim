# Correlation Visualization Interpretation

Generated: 2026-06-05T10:03:00

Dataset: `master_analysis_dataset_1990_2022_standardized.csv`

No propensity score models or hazard models were run.

## Visual 1: Pearson Correlation Heatmap

File: `outputs/figures/feature_redundancy/pearson_correlation_heatmap_final.png`

Technical interpretation: Pearson correlations were calculated only for final numeric candidate modeling features. The color scale is fixed from -1 to +1, values are printed in each cell, orange borders mark `|r| >= 0.70`, and black borders mark `|r| >= 0.85`.

Key findings:
- Aliyah year vs Unemployment at Aliyah: r = -0.89
- Aliyah year vs Inflation at Aliyah: r = -0.81
- Aliyah year vs Passport strength: r = 0.79
- Passport strength vs Unemployment at Aliyah: r = -0.76

Modeling implications: linear redundancy is concentrated in calendar/macro context and a small number of closely related service indicators. Administrative and duplicate variables have already been removed from the visual.

Recommendation: use this heatmap to justify excluding raw duplicate fields and to monitor macro-year collinearity when building the propensity score and hazard specifications.

## Visual 2: Spearman Correlation Heatmap

File: `outputs/figures/feature_redundancy/spearman_correlation_heatmap_final.png`

Technical interpretation: Spearman correlations were calculated only for final numeric candidate modeling features. This view captures monotonic relationships and is more robust to skewed feature distributions.

Key findings:
- Aliyah year vs Inflation at Aliyah: rho = -0.90
- Aliyah year vs Unemployment at Aliyah: rho = -0.82
- Aliyah year vs Passport strength: rho = 0.80
- Passport strength vs Unemployment at Aliyah: rho = -0.73

Modeling implications: monotonic redundancy broadly matches the Pearson findings, supporting the conclusion that the retained constructs are mostly distinct except for expected calendar/macro overlap.

Recommendation: keep the final candidate set, but treat highly year-linked macro variables with caution and avoid adding follow-up-window macro variants to the primary propensity score model.

## Visual 3: VIF Ranking Chart

File: `outputs/figures/feature_redundancy/vif_ranking_chart_final.png`

Technical interpretation: VIF was recomputed only on final numeric candidate modeling features, excluding IDs, source fields, audit flags, raw duplicates, original service duplicates, and `num_services_used`.

Key findings:
- Aliyah year: VIF = 10.51 (>10)
- Passport strength: VIF = 5.63 (>5)
- Unemployment at Aliyah: VIF = 5.59 (>5)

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

- IDs and administrative/source fields
- outcome fields (`left_israel_original`, `leave_year`, leave-year duplicates)
- duplicate original service flags
- raw/redundant variants (`gdp_origin_ppp`, `gdp_gap_absolute`, `jewish_population_size`)
- audit/provenance missingness and approximation flags
- `num_services_used` from the primary hazard specification because it summarizes the individual service flags

## Unique Information Retained

- Antisemitism index
- Jewish community size (log)
- Age at Aliyah
- most individual service-use indicators after original duplicate fields are excluded

## Final Recommendation

Proceed with the final modeling feature set shown in the visualizations. Use the full heatmaps for methods appendix/detail and use the executive heatmaps for presentation slides.
