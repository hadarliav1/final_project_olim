from __future__ import annotations

import json
import zipfile
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROCESSED = DATA / "processed"
FEATURES = DATA / "features"

ORIGINAL = DATA / "unified_dataset.csv"
ALL_FEATURES_ZIP = ROOT / "all_features_by_id.csv.zip"
ALL_FEATURES_MEMBER = "all_features_by_id.csv"
ID_BRIDGE = PROCESSED / "immigrants_clean_pre_2023.csv"
PRE_ALIYAH_MASTER = PROCESSED / "master_pre_aliyah_feature_dataset.csv"

OUT_MASTER = ROOT / "master_analysis_dataset.csv"
OUT_INVENTORY = ROOT / "feature_merge_inventory.csv"
OUT_QUALITY = ROOT / "master_dataset_quality_report.csv"
OUT_COVERAGE = ROOT / "master_feature_coverage_summary.csv"
OUT_DICTIONARY = ROOT / "master_feature_dictionary.csv"
OUT_LOG = ROOT / "master_dataset_build_log.md"

REMOVED_PATTERNS = (
    "jewish_share",
    "jewish_rarity",
    "non_jewish_probability",
    "total_population",
    "jewish_population_share",
)


FEATURE_TABLES = [
    ORIGINAL,
    ALL_FEATURES_ZIP,
    PRE_ALIYAH_MASTER,
    FEATURES / "gdp_pre_aliyah_features_harmonized.csv",
    FEATURES / "gdp_gap_features_harmonized.csv",
    FEATURES / "jewish_community_pre_aliyah.csv",
    PROCESSED / "passport_strength_redundancy_analysis_sample.csv",
    PROCESSED / "passport_strength_demig_recovered_rows.csv",
    FEATURES / "antisemitism_pre_aliyah.csv",
    FEATURES / "non_jewish_probability_pre_aliyah.csv",
    FEATURES / "democracy_pre_aliyah.csv",
    FEATURES / "family_cell_type.csv",
]


PRE_FEATURE_COLUMNS = [
    "gdp_origin_ppp",
    "gdp_source_flag",
    "gdp_missing_flag",
    "gdp_gap_ratio",
    "gdp_gap_absolute",
    "gdp_gap_source_flag",
    "source_consistency_status",
    "gdp_gap_missing_flag",
    "jewish_population_size",
    "jewish_population_log",
    "jewish_community_source",
    "jewish_community_source_flag",
    "jewish_community_missing_flag",
    "jewish_community_approximation_flag",
    "passport_strength_score",
    "passport_strength_source",
    "passport_source_flag",
    "passport_strength_missing_flag",
    "antisemitism_score",
    "antisemitism_source",
    "antisemitism_source_flag",
    "antisemitism_missing_flag",
    "antisemitism_approximation_flag",
]


DESCRIPTIONS = {
    "gdp_origin_ppp": (
        "Origin-country GDP per capita PPP aligned to the pre-Aliyah period.",
        "Economic",
        "World Bank WDI PPP and Maddison historical reconstruction",
        "Pre-Aliyah source year/window; historical reconstruction where needed",
    ),
    "gdp_gap_ratio": (
        "Ratio of origin-country GDP PPP to Israel GDP PPP.",
        "Economic",
        "World Bank/Maddison source-consistent GDP gap feature table",
        "Pre-Aliyah source-matched origin and Israel reference years",
    ),
    "gdp_gap_absolute": (
        "Absolute GDP per capita PPP distance between origin country and Israel.",
        "Economic",
        "World Bank/Maddison source-consistent GDP gap feature table",
        "Pre-Aliyah source-matched origin and Israel reference years",
    ),
    "jewish_population_size": (
        "Core Jewish population size in the immigrant's origin country/entity.",
        "Community",
        "AJYB/DellaPergola/Berman Jewish DataBank-derived feature table",
        "Historical-entity reconstruction where available; 2020 source proxy for some origins",
    ),
    "jewish_population_log": (
        "Log-transformed Jewish community population size.",
        "Community",
        "AJYB/DellaPergola/Berman Jewish DataBank-derived feature table",
        "Historical-entity reconstruction where available; 2020 source proxy for some origins",
    ),
    "passport_strength_score": (
        "Origin-country passport mobility/visa-free access score.",
        "Mobility",
        "DEMIG VISA/IATA TIM and Henley Passport Index artifacts",
        "Source-backed Aliyah-year or source-period alignment where covered",
    ),
    "antisemitism_score": (
        "Origin-country antisemitism environment score.",
        "Social Context",
        "ADL Global 100 2014 with documented approximations",
        "Mostly cross-sectional 2014 proxy; successor/regional approximations for some historical entities",
    ),
}


POST_CATEGORY_RULES = [
    ("inflation", "Post-Aliyah Support", "Israel macro condition"),
    ("unemployment", "Post-Aliyah Support", "Israel macro condition"),
    ("macro_window", "Post-Aliyah Support", "Israel macro observation window"),
    ("trend", "Post-Aliyah Support", "Israel macro trend"),
    ("emp_weight", "Post-Aliyah Support", "Employability weighting"),
    ("employability", "Post-Aliyah Support", "Employability feature"),
    ("profession_bucket", "Post-Aliyah Support", "Employability feature"),
    ("age_at_aliyah", "Post-Aliyah Support", "Employability feature"),
    ("num_services", "Post-Aliyah Support", "Absorption-service usage"),
    ("n_services", "Post-Aliyah Support", "Absorption-service usage"),
    ("service_typicality", "Post-Aliyah Support", "Absorption-service timing typicality"),
    ("used_", "Post-Aliyah Support", "Absorption-service usage flag"),
    ("typicality_", "Post-Aliyah Support", "Absorption-service timing typicality"),
]


def read_all_features() -> pd.DataFrame:
    with zipfile.ZipFile(ALL_FEATURES_ZIP) as zf:
        with zf.open(ALL_FEATURES_MEMBER) as fh:
            return pd.read_csv(fh)


def table_info(path: Path) -> dict:
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as zf:
            with zf.open(ALL_FEATURES_MEMBER) as fh:
                sample = pd.read_csv(fh, nrows=0)
            with zf.open(ALL_FEATURES_MEMBER) as fh:
                row_count = sum(1 for _ in fh) - 1
        columns = list(sample.columns)
    else:
        sample = pd.read_csv(path, nrows=0)
        row_count = sum(1 for _ in path.open("rb")) - 1
        columns = list(sample.columns)

    join_keys = [c for c in ["immigrant_id", "id", "person_id", "aliyah_year", "שנת עליה"] if c in columns]
    if path == ORIGINAL:
        feature_columns = [c for c in columns if c != "person_id"]
    elif path == ALL_FEATURES_ZIP:
        feature_columns = [c for c in columns if c != "id"]
    else:
        feature_columns = [c for c in columns if c not in {"immigrant_id", "id", "person_id"}]

    recommendation = "INCLUDED"
    lower_cols = " ".join(feature_columns).lower()
    if any(pattern in lower_cols for pattern in REMOVED_PATTERNS):
        recommendation = "REMOVE"
    if "jewish_community_pre_aliyah" in str(path):
        recommendation = "PARTIAL INCLUDED - community size/log retained; Jewish share column excluded"
    if "democracy_pre_aliyah" in str(path):
        recommendation = "NOT INCLUDED - not in approved retained feature set"
    if "family_cell_type" in str(path):
        recommendation = "NOT INCLUDED - auxiliary table, original family column retained"

    return {
        "path": str(path.relative_to(ROOT)),
        "row_count": row_count,
        "join_keys": "; ".join(join_keys),
        "feature_columns": "; ".join(feature_columns),
        "feature_column_count": len(feature_columns),
        "merge_status": recommendation,
    }


def build_inventory() -> pd.DataFrame:
    rows = [table_info(path) for path in FEATURE_TABLES if path.exists()]
    inventory = pd.DataFrame(rows)
    inventory.to_csv(OUT_INVENTORY, index=False)
    return inventory


def build_pre_aliyah_features() -> pd.DataFrame:
    bridge = pd.read_csv(ID_BRIDGE, usecols=["immigrant_id", "person_id"])
    if bridge["person_id"].duplicated().any() or bridge["immigrant_id"].duplicated().any():
        raise ValueError("ID bridge is not one-to-one.")

    pre = pd.read_csv(PRE_ALIYAH_MASTER, usecols=["immigrant_id", *PRE_FEATURE_COLUMNS])
    pre = pre.merge(bridge, on="immigrant_id", how="left", validate="one_to_one")
    if pre["person_id"].isna().any():
        raise ValueError("Some pre-Aliyah feature rows could not be mapped to ZIP/original IDs.")

    pre = pre.drop(columns=["immigrant_id"]).rename(columns={"person_id": "immigrant_id"})
    pre["immigrant_id"] = pre["immigrant_id"].astype("int64")
    if pre["immigrant_id"].duplicated().any():
        raise ValueError("Mapped pre-Aliyah features are not unique by immigrant_id.")
    return pre


def assert_removed_features_absent(columns: list[str]) -> None:
    bad = [c for c in columns if any(pattern in c.lower() for pattern in REMOVED_PATTERNS)]
    if bad:
        raise ValueError(f"Removed feature columns remain in master dataset: {bad}")


def build_master_dataset() -> tuple[pd.DataFrame, dict]:
    original = pd.read_csv(ORIGINAL).rename(columns={"person_id": "immigrant_id"})
    all_features = read_all_features().rename(columns={"id": "immigrant_id"})
    pre = build_pre_aliyah_features()

    if original["immigrant_id"].duplicated().any():
        raise ValueError("Original dataset contains duplicate immigrant_id values.")
    if all_features["immigrant_id"].duplicated().any():
        raise ValueError("ZIP feature dataset contains duplicate IDs.")

    master = original.merge(all_features, on="immigrant_id", how="left", validate="one_to_one")
    master = master.merge(pre, on="immigrant_id", how="left", validate="one_to_one")

    assert_removed_features_absent(list(master.columns))

    master.to_csv(OUT_MASTER, index=False)

    validation = {
        "original_rows": len(original),
        "zip_feature_rows": len(all_features),
        "pre_aliyah_mapped_rows": len(pre),
        "master_rows": len(master),
        "master_unique_immigrant_ids": int(master["immigrant_id"].nunique()),
        "duplicate_immigrant_ids": int(len(master) - master["immigrant_id"].nunique()),
        "row_count_matches_original": bool(len(master) == len(original)),
        "immigrant_id_uniqueness_preserved": bool(master["immigrant_id"].nunique() == len(master)),
        "zip_ids_all_matched": bool(master["aliyah_year"].notna().all()),
        "removed_features_absent": True,
    }
    return master, validation


def build_quality_report(master: pd.DataFrame) -> pd.DataFrame:
    rows = []
    total = len(master)
    for col in master.columns:
        missing = int(master[col].isna().sum())
        rows.append(
            {
                "column": col,
                "missing_count": missing,
                "missing_percentage": missing / total * 100,
                "data_type": str(master[col].dtype),
                "distinct_value_count": int(master[col].nunique(dropna=True)),
            }
        )
    report = pd.DataFrame(rows)
    report.to_csv(OUT_QUALITY, index=False)
    return report


def included_feature_columns(master: pd.DataFrame) -> list[str]:
    original_cols = set(pd.read_csv(ORIGINAL, nrows=0).rename(columns={"person_id": "immigrant_id"}).columns)
    return [c for c in master.columns if c not in original_cols and c != "immigrant_id"]


def build_coverage(master: pd.DataFrame) -> pd.DataFrame:
    total = len(master)
    rows = []
    for col in included_feature_columns(master):
        missing = int(master[col].isna().sum())
        rows.append(
            {
                "feature": col,
                "covered_rows": total - missing,
                "missing_rows": missing,
                "coverage_percentage": (total - missing) / total * 100,
            }
        )
    coverage = pd.DataFrame(rows)
    coverage.to_csv(OUT_COVERAGE, index=False)
    return coverage


def dictionary_row(feature: str) -> dict:
    if feature in DESCRIPTIONS:
        description, category, source, alignment = DESCRIPTIONS[feature]
    elif feature.endswith("_missing_flag"):
        base = feature.removesuffix("_missing_flag")
        description = f"Missingness indicator for {base}."
        category = "Missingness Flag"
        source = "Derived during feature consolidation or retained from source feature table"
        alignment = "Same as corresponding feature"
    elif feature.endswith("_source_flag") or feature.endswith("_source"):
        description = f"Source/provenance flag for {feature.replace('_', ' ')}."
        category = "Feature Source Flag"
        source = "Retained from source feature table"
        alignment = "Same as corresponding feature"
    elif feature.endswith("_approximation_flag"):
        description = f"Approximation indicator for {feature.replace('_approximation_flag', '')}."
        category = "Missingness Flag"
        source = "Retained from source feature table"
        alignment = "Same as corresponding feature"
    else:
        category = "Post-Aliyah Support"
        source_type = "Post-Aliyah service/macro all-features ZIP"
        for token, cat, desc in POST_CATEGORY_RULES:
            if token in feature:
                category = cat
                source_type = desc
                break
        description = feature.replace("_", " ").capitalize() + "."
        source = f"all_features_by_id.csv.zip; {source_type}"
        alignment = "At Aliyah, first-five-year/pre-leave window, or service-use timing as defined in ZIP metadata"

    return {
        "feature_name": feature,
        "description": description,
        "source": source,
        "time_alignment_method": alignment,
        "feature_category": category,
    }


def build_dictionary(master: pd.DataFrame) -> pd.DataFrame:
    rows = [dictionary_row(feature) for feature in included_feature_columns(master)]
    dictionary = pd.DataFrame(rows)
    dictionary.to_csv(OUT_DICTIONARY, index=False)
    return dictionary


def write_log(validation: dict, inventory: pd.DataFrame, coverage: pd.DataFrame, quality: pd.DataFrame) -> None:
    approved = [
        "GDP per capita PPP",
        "GDP Gap relative to Israel",
        "Jewish Community Size",
        "Passport Strength",
        "Antisemitism Environment Index",
        "all approved post-Aliyah ZIP features",
    ]
    removed = ["Jewish Share / Jewish Rarity", "non_jewish_probability", "jewish_share"]
    payload = json.dumps(validation, indent=2, ensure_ascii=False)
    md = f"""# Master Dataset Build Log

Build timestamp: {datetime.now().isoformat(timespec="seconds")}

## Inputs

- Original dataset: `{ORIGINAL.relative_to(ROOT)}`
- ZIP/key-authoritative post-Aliyah features: `{ALL_FEATURES_ZIP.relative_to(ROOT)}` (`id`)
- Pre-Aliyah feature bridge: `{ID_BRIDGE.relative_to(ROOT)}` (`immigrant_id` -> `person_id`)
- Pre-Aliyah approved feature table: `{PRE_ALIYAH_MASTER.relative_to(ROOT)}`

## ID Rule

The master dataset uses the integer person ID from the ZIP file (`all_features_by_id.csv:id`) and original dataset (`data/unified_dataset.csv:person_id`). This ID is written as `immigrant_id`. No new ID was generated.

## Approved Features Included

{chr(10).join(f"- {item}" for item in approved)}

## Removed Features Excluded

{chr(10).join(f"- {item}" for item in removed)}

## Validation

```json
{payload}
```

## Output Files

- `{OUT_MASTER.name}`: {validation["master_rows"]:,} rows
- `{OUT_INVENTORY.name}`: {len(inventory):,} inventoried tables
- `{OUT_QUALITY.name}`: {len(quality):,} columns audited
- `{OUT_COVERAGE.name}`: {len(coverage):,} feature columns summarized
- `{OUT_DICTIONARY.name}`: {len(coverage):,} feature definitions

## Readiness

The row count matches the original dataset, `immigrant_id` is unique, removed Jewish Share/Jewish Rarity columns are absent, and the feature coverage report is ready for the next correlation/redundancy phase.
"""
    OUT_LOG.write_text(md)


def main() -> None:
    inventory = build_inventory()
    master, validation = build_master_dataset()
    quality = build_quality_report(master)
    coverage = build_coverage(master)
    build_dictionary(master)
    write_log(validation, inventory, coverage, quality)
    print(json.dumps(validation, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
