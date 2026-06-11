from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


HISTORICAL_GDP_SOURCE_FEASIBILITY = {
    'בריה"מ': {
        "historical_entity_english": "Former Soviet Union / USSR",
        "recommended_source": "Maddison Project Database 2023 via official/OWID release",
        "recommended_series": "Former Soviet Union aggregate GDP per capita",
        "feasibility_status": "high_feasibility_group_level_reconstruction",
        "recoverable": True,
        "rationale": (
            "Maddison/OWID documentation explicitly notes extended series for the former "
            "Soviet Union based on successor-state GDP and population data."
        ),
    },
    "יוגוסלביה": {
        "historical_entity_english": "Former Yugoslavia",
        "recommended_source": "Maddison Project Database 2023 via official/OWID release",
        "recommended_series": "Former Yugoslavia aggregate GDP per capita",
        "feasibility_status": "high_feasibility_group_level_reconstruction",
        "recoverable": True,
        "rationale": (
            "Maddison/OWID documentation explicitly notes extended series for former "
            "Yugoslavia based on successor-state GDP and population data."
        ),
    },
    "צ'כוסלובקיה": {
        "historical_entity_english": "Former Czechoslovakia",
        "recommended_source": "Maddison Project Database 2023 via official/OWID release",
        "recommended_series": "Former Czechoslovakia aggregate GDP per capita",
        "feasibility_status": "high_feasibility_group_level_reconstruction",
        "recoverable": True,
        "rationale": (
            "Maddison/OWID documentation explicitly notes extended series for former "
            "Czechoslovakia based on successor-state GDP and population data."
        ),
    },
    "גרמניה המזרחית": {
        "historical_entity_english": "East Germany",
        "recommended_source": "specialized German historical national accounts required",
        "recommended_series": "East Germany-specific GDP per capita, if source-backed",
        "feasibility_status": "low_feasibility_not_recommended_for_primary_pipeline",
        "recoverable": False,
        "rationale": (
            "A broadly comparable Maddison/World Bank-style East Germany series was not "
            "identified for immediate production use; cohort size is very small."
        ),
    },
    "גרמניה המערבית": {
        "historical_entity_english": "West Germany",
        "recommended_source": "specialized German historical national accounts required",
        "recommended_series": "West Germany-specific GDP per capita, if source-backed",
        "feasibility_status": "low_feasibility_not_recommended_for_primary_pipeline",
        "recoverable": False,
        "rationale": (
            "Mapping to modern Germany would erase historical differences; a specific "
            "West Germany series would be needed, but cohort size is very small."
        ),
    },
    "ויטנאם הדרומית": {
        "historical_entity_english": "South Vietnam",
        "recommended_source": "specialized historical national accounts required",
        "recommended_series": "South Vietnam-specific GDP per capita, if source-backed",
        "feasibility_status": "low_feasibility_not_recommended_for_primary_pipeline",
        "recoverable": False,
        "rationale": (
            "No immediately compatible broad historical PPP source was identified; cohort "
            "size is very small."
        ),
    },
}


def build_feasibility(gdp_features_path: Path, output_path: Path) -> pd.DataFrame:
    gdp = pd.read_csv(
        gdp_features_path,
        usecols=["origin_country", "gdp_missing_flag", "quality_flag"],
        low_memory=False,
    )
    missing = gdp.loc[gdp["gdp_missing_flag"].astype(bool)].copy()
    total_rows = len(gdp)
    total_missing = len(missing)

    rows = []
    for country, meta in HISTORICAL_GDP_SOURCE_FEASIBILITY.items():
        count = int(missing.loc[missing["origin_country"].eq(country)].shape[0])
        rows.append(
            {
                "origin_country": country,
                **meta,
                "currently_gdp_missing_rows": count,
                "pct_full_dataset": count / total_rows * 100,
                "pct_current_gdp_missing": count / total_missing * 100 if total_missing else 0,
                "potentially_recoverable_rows": count if meta["recoverable"] else 0,
                "remaining_missing_after_reconstruction_rows": 0
                if meta["recoverable"]
                else count,
            }
        )
    out = pd.DataFrame(rows)
    total_recoverable = int(out["potentially_recoverable_rows"].sum())
    summary = pd.DataFrame(
        [
            {
                "origin_country": "__SUMMARY__",
                "historical_entity_english": "",
                "recommended_source": "",
                "recommended_series": "",
                "feasibility_status": "aggregate_feasibility",
                "recoverable": "",
                "rationale": (
                    "Potential recovery assumes Maddison historical aggregate GDP can be "
                    "validated and kept separate from World Bank GDP in a historical-source layer."
                ),
                "currently_gdp_missing_rows": total_missing,
                "pct_full_dataset": total_missing / total_rows * 100,
                "pct_current_gdp_missing": 100.0,
                "potentially_recoverable_rows": total_recoverable,
                "remaining_missing_after_reconstruction_rows": total_missing - total_recoverable,
            }
        ]
    )
    result = pd.concat([summary, out], ignore_index=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gdp-features", default="data/features/gdp_pre_aliyah_features.csv")
    parser.add_argument(
        "--output", default="data/processed/historical_gdp_feasibility_analysis.csv"
    )
    args = parser.parse_args()
    result = build_feasibility(Path(args.gdp_features), Path(args.output))
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
