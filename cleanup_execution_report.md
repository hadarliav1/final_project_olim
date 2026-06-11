# Cleanup Execution Report

Executed: 2026-06-05T09:26:58

## Actions Performed

- Created archive folder: `archive/cleanup_2026_06_05/`
- Created rejected-feature archive: `archive/rejected_features/`
- Moved files classified as `ARCHIVE` into `archive/cleanup_2026_06_05/` while preserving relative paths.
- Moved rejected feature-family artifacts into `archive/rejected_features/<family>/` while preserving relative paths.
- Deleted only `.DS_Store`, `.pyc`, and empty `__pycache__` directories.

## Counts

| Metric | Count |
| --- | ---: |
| Files archived to cleanup folder | 80 |
| Files archived to rejected features | 50 |
| Total files archived | 130 |
| Files/directories deleted | 18 |
| Active files kept after cleanup | 115 |

## Final Project Size

- Active project size excluding `archive/`: `4.4 GB`
- Total project size including `archive/`: `8.3 GB`

## Rejected Feature Archive Counts

- `democracy`: 10 files
- `happiness`: 7 files
- `jewish_rarity`: 5 files
- `jewish_share`: 20 files
- `non_jewish_probability`: 8 files

## Required Asset Validation

| Required asset | Exists |
| --- | --- |
| `master_analysis_dataset_1990_2022_standardized.csv` | True |
| `master_feature_dictionary.csv` | True |
| All approved feature datasets | True |
| All approved feature-generation/build scripts | True |

## Approved Feature Dataset Checks

- `data/features/gdp_pre_aliyah_features.csv`: present
- `data/features/gdp_pre_aliyah_features_harmonized.csv`: present
- `data/features/gdp_gap_features_harmonized.csv`: present
- `data/features/historical_gdp_features.csv`: present
- `data/features/israel_historical_gdp_maddison.csv`: present
- `data/features/jewish_community_pre_aliyah.csv`: present
- `data/features/antisemitism_pre_aliyah.csv`: present
- `data/processed/master_pre_aliyah_feature_dataset.csv`: present
- `all_features_by_id.csv.zip`: present

## Approved Script Checks

- `src/build_gdp_pre_aliyah_features.py`: present
- `src/build_historical_gdp_reconstruction.py`: present
- `src/rebuild_gdp_gap_historical_israel.py`: present
- `src/build_jewish_community_feature.py`: present
- `src/build_antisemitism_pre_aliyah.py`: present
- `src/build_master_analysis_dataset_1990_2022.py`: present
- `src/standardize_column_names_1990_2022.py`: present
- `src/pre_aliyah_pipeline.py`: present
- `src/build_passport_strength_final_visual.py`: present
- `src/build_passport_antisemitism_visual_section.py`: present
- `src/certify_master_dataset_1990_2022.py`: present

## Deleted Items

- `.DS_Store`
- `outputs/.DS_Store`
- `outputs/figures/.DS_Store`
- `src/__pycache__/pre_aliyah_pipeline.cpython-312.pyc`
- `src/__pycache__/build_gdp_interpretation_visuals.cpython-312.pyc`
- `src/__pycache__/build_master_analysis_dataset.cpython-312.pyc`
- `src/__pycache__/apply_country_manual_review.cpython-312.pyc`
- `src/__pycache__/build_country_crosswalk.cpython-312.pyc`
- `src/__pycache__/build_historical_gdp_reconstruction.cpython-312.pyc`
- `src/__pycache__/rebuild_gdp_gap_historical_israel.cpython-312.pyc`
- `src/__pycache__/audit_passport_strength_coverage.cpython-312.pyc`
- `src/__pycache__/build_gdp_pre_aliyah_features.cpython-312.pyc`
- `src/__pycache__/analyze_historical_country_distribution.cpython-312.pyc`
- `src/__pycache__/analyze_historical_gdp_feasibility.cpython-312.pyc`
- `src/__pycache__/build_gdp_gap_interpretation_visuals.cpython-312.pyc`
- `src/__pycache__/write_country_manual_review_summary.cpython-312.pyc`
- `src/__pycache__/audit_gdp_gap_validation.cpython-312.pyc`
- `src/__pycache__/`

## Skipped Items

- None

## Final Status

The active project directory now retains the final modeling dataset, approved feature tables, approved post-Aliyah feature dataset, raw/source datasets, mapping tables, config files, production scripts, feature-generation scripts, and feature dictionaries.

The project is ready to proceed to Correlation & Feature Redundancy Analysis.
