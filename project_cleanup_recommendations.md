# Project Cleanup Recommendations

Generated: 2026-06-05T09:23:22

This is a dry-run cleanup plan only. No files were moved or deleted.

## Summary

| Category | Files | Total size |
| --- | ---: | ---: |
| KEEP | 114 | 5.8 GB |
| ARCHIVE | 82 | 1.6 GB |
| DELETE | 17 | 252.6 KB |
| REVIEW_MANUALLY | 46 | 807.2 MB |

## Cleanup Rules Applied

- Kept the final active modeling dataset: `master_analysis_dataset_1990_2022_standardized.csv`.
- Kept final approved master documentation: `master_feature_dictionary.csv`.
- Kept all raw/source datasets, external datasets, mappings, config files, and production feature tables.
- Kept protected GDP, GDP Gap, Passport Strength, Jewish Community Size, and Antisemitism assets.
- Kept feature-generation, feature-merge, master-build, standardization, and certification scripts.
- Recommended archiving intermediate reports, older master datasets, validation outputs, and debugging artifacts.
- Recommended deleting only generated OS metadata and Python bytecode caches.
- Flagged non-approved or appendix feature artifacts for manual review rather than deletion.

## Files To Keep

Full list is in `project_cleanup_inventory.csv`. Representative active/reproducibility files:

- `all_features_by_id.csv.zip` (30.3 MB): Approved post-Aliyah feature dataset used in production merge.
- `all_features_by_id_metadata.md` (9.6 KB): Metadata for approved post-Aliyah feature dataset.
- `archive/master_analysis_dataset_full_population_1990_2025.csv` (1.5 GB): Already archived historical artifact; leave in archive.
- `column_name_translation_dictionary.csv` (11.4 KB): Final active modeling artifact or current cleanup output.
- `config/pre_aliyah_sources.yaml` (2.3 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/external/antisemitism/adl_global100_2014_country_scores.csv` (21.3 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/external/democracy/electoral_democracy_index_owid.csv` (1.1 MB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/external/democracy/liberal_democracy_index_owid.csv` (1.0 MB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/external/happiness/happiness_cantril_ladder_owid.csv` (55.5 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/features/antisemitism_pre_aliyah.csv` (267.4 MB): Production dataset used to build approved master/features.
- `data/features/gdp_gap_features_harmonized.csv` (541.2 MB): Production dataset used to build approved master/features.
- `data/features/gdp_pre_aliyah_features.csv` (217.5 MB): Production dataset used to build approved master/features.
- `data/features/gdp_pre_aliyah_features_harmonized.csv` (158.8 MB): Production dataset used to build approved master/features.
- `data/features/historical_gdp_features.csv` (95.3 MB): Production dataset used to build approved master/features.
- `data/features/israel_historical_gdp_maddison.csv` (5.6 KB): Production dataset used to build approved master/features.
- `data/features/jewish_community_pre_aliyah.csv` (434.9 MB): Production dataset used to build approved master/features.
- `data/gdp/API_NY.GDP.PCAP.CD_DS2_en_csv_v2_121663.csv` (296.4 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/gdp/API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1700.csv` (208.5 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/gdp/Metadata_Country_API_NY.GDP.PCAP.CD_DS2_en_csv_v2_121663.csv` (61.0 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/gdp/Metadata_Country_API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1700.csv` (61.0 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/gdp/Metadata_Indicator_API_NY.GDP.PCAP.CD_DS2_en_csv_v2_121663.csv` (894 B): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/gdp/Metadata_Indicator_API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1700.csv` (2.2 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/jewish_population/1990_World_and_US_Jewish_Population_Analysis_Schmelz_DellaPergola_1992.pdf` (391.2 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/jewish_population/API_SP.POP.TOTL_DS2_en_csv_v2_127039.csv` (190.1 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/jewish_population/Metadata_Country_API_SP.POP.TOTL_DS2_en_csv_v2_127039.csv` (61.0 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/jewish_population/Metadata_Indicator_API_SP.POP.TOTL_DS2_en_csv_v2_127039.csv` (894 B): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/jewish_population/jewish_population_by_country_wikipedia.html` (677.5 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/mappings/iso2_iso3_crosswalk_TEMPLATE.csv` (111 B): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/mappings/origin_country_manual_review_decisions.csv` (16.4 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/mappings/origin_country_to_iso3.csv` (46.1 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/mappings/origin_country_to_iso3_TEMPLATE.csv` (242 B): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/passport_power/README.md` (947 B): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/passport_power/demig/demig_passport_power_1990_2005.csv` (120.8 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/passport_power/demig/demig_visa_full_edition.xlsx` (26.4 MB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/passport_power/henley_rank_by_year_2006_2025.csv` (121.7 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/processed/immigrants_clean_pre_2023.csv` (284.8 MB): Production dataset used to build approved master/features.
- `data/processed/master_pre_aliyah_feature_dataset.csv` (652.9 MB): Production dataset used to build approved master/features.
- `data/raw/maddison/download_manifest.csv` (514 B): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/raw/maddison/mpd2023_web.xlsx` (4.7 MB): Source/config/mapping data needed for reproducibility or approved feature generation.
- `data/raw/world_bank/API_NY.GDP.PCAP.PP.KD_DS2_en_csv.zip` (90.2 KB): Source/config/mapping data needed for reproducibility or approved feature generation.
- ... 74 more listed in `project_cleanup_inventory.csv`

## Files To Archive

These should be moved under `archive/` only after approval. Largest/highest-impact archive candidates:

- `master_analysis_dataset_1990_2022.csv` (1.4 GB): Older unstandardized master dataset; superseded for active modeling by standardized master.
- `data/processed/passport_strength_redundancy_analysis_sample.csv` (165.5 MB): Intermediate validation/investigation output for an approved feature; preserve for reproducibility.
- `data/processed/passport_strength_demig_recovered_rows.csv` (49.8 MB): Intermediate validation/investigation output for an approved feature; preserve for reproducibility.
- `data/processed/passport_strength_demig_duplicate_code_years.csv` (215.1 KB): Intermediate validation/investigation output for an approved feature; preserve for reproducibility.
- `data/processed/passport_strength_redundancy_country_year_divergence.csv` (85.1 KB): Intermediate validation/investigation output for an approved feature; preserve for reproducibility.
- `data/processed/historical_country_distribution_analysis.csv` (58.5 KB): Intermediate processed validation/debugging artifact.
- `data/processed/passport_strength_missing_by_country.csv` (40.2 KB): Intermediate validation/investigation output for an approved feature; preserve for reproducibility.
- `cohort_integrity_audit.csv` (15.8 KB): Intermediate cohort audit output.
- `docs/historical_country_methodology_assessment.md` (15.3 KB): Historical source evaluation or investigation memo; preserve outside active workspace.
- `src/audit_jewish_share_robustness.py` (15.2 KB): Audit script from iterative validation; preserve outside active workspace if not rerun regularly.
- `data/processed/antisemitism_country_coverage_audit.csv` (14.0 KB): Intermediate validation/investigation output for an approved feature; preserve for reproducibility.
- `data/processed/jewish_community_missing_rows_detail.csv` (13.2 KB): Intermediate validation/investigation output for an approved feature; preserve for reproducibility.

## Files Safe To Delete

These are generated caches or OS metadata and can be deleted after approval:

- `src/__pycache__/rebuild_gdp_gap_historical_israel.cpython-312.pyc` (31.1 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/audit_gdp_gap_validation.cpython-312.pyc` (30.2 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/build_gdp_interpretation_visuals.cpython-312.pyc` (23.9 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/build_gdp_pre_aliyah_features.cpython-312.pyc` (20.8 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/build_master_analysis_dataset.cpython-312.pyc` (20.5 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/audit_passport_strength_coverage.cpython-312.pyc` (20.4 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/pre_aliyah_pipeline.cpython-312.pyc` (19.9 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/build_gdp_gap_interpretation_visuals.cpython-312.pyc` (19.7 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/build_historical_gdp_reconstruction.cpython-312.pyc` (16.2 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/build_country_crosswalk.cpython-312.pyc` (9.7 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/analyze_historical_country_distribution.cpython-312.pyc` (7.0 KB): Python bytecode cache; generated automatically from source scripts.
- `.DS_Store` (6.0 KB): macOS metadata file; generated automatically and not needed for reproducibility.
- `outputs/.DS_Store` (6.0 KB): macOS metadata file; generated automatically and not needed for reproducibility.
- `outputs/figures/.DS_Store` (6.0 KB): macOS metadata file; generated automatically and not needed for reproducibility.
- `src/__pycache__/write_country_manual_review_summary.cpython-312.pyc` (5.6 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/analyze_historical_gdp_feasibility.cpython-312.pyc` (5.3 KB): Python bytecode cache; generated automatically from source scripts.
- `src/__pycache__/apply_country_manual_review.cpython-312.pyc` (4.1 KB): Python bytecode cache; generated automatically from source scripts.

## Files Requiring Manual Review

These are not recommended for automatic deletion. Most are non-approved or appendix feature artifacts that may still support thesis narrative decisions:

- `data/features/non_jewish_probability_pre_aliyah.csv` (472.7 MB): Feature table not currently in approved final master; confirm thesis relevance before archiving.
- `data/features/democracy_pre_aliyah.csv` (234.7 MB): Feature table not currently in approved final master; confirm thesis relevance before archiving.
- `data/features/family_cell_type.csv` (98.5 MB): Feature table not currently in approved final master; confirm thesis relevance before archiving.
- `outputs/figures/pre_aliyah_non_jewish_probability/jewish_share_country_composition_scatter.png` (280.9 KB): Visualization for non-approved or appendix feature; review before archiving.
- `outputs/figures/pre_aliyah_non_jewish_probability/non_jewish_probability_visual_2.png` (280.9 KB): Visualization for non-approved or appendix feature; review before archiving.
- `data/processed/jewish_share_origin_year_assignment_detail.csv` (206.4 KB): Processed artifact for non-approved or appendix feature; review before archiving.
- `outputs/figures/pre_aliyah_non_jewish_probability/jewish_rarity_best_representation.png` (132.5 KB): Visualization for non-approved or appendix feature; review before archiving.
- `outputs/figures/pre_aliyah_non_jewish_probability/non_jewish_probability_visual_1.png` (110.9 KB): Visualization for non-approved or appendix feature; review before archiving.
- `outputs/figures/pre_aliyah_democracy/democracy_visual_1.png` (109.4 KB): Visualization for non-approved or appendix feature; review before archiving.
- `outputs/figures/pre_aliyah_democracy/democracy_visual_2.png` (101.9 KB): Visualization for non-approved or appendix feature; review before archiving.
- `src/run_pre_aliyah_feature_governance_audit.py` (29.5 KB): Script role is unclear from filename; review before cleanup action.
- `src/finalize_jewish_share_methodological_decision.py` (15.8 KB): Analysis script for non-approved or appendix feature; review before archiving.

## Recommended Next Step

After you approve, run a separate cleanup execution pass that:

1. Creates an archive subfolder such as `archive/cleanup_2026_06_05/`.
2. Moves all `ARCHIVE` files there while preserving relative paths.
3. Deletes only `DELETE` files.
4. Leaves `KEEP` and `REVIEW_MANUALLY` untouched.

No cleanup execution has been performed yet.
