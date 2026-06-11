from __future__ import annotations

import csv
import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "project_cleanup_inventory.csv"
CLEANUP_ARCHIVE = ROOT / "archive" / "cleanup_2026_06_05"
REJECTED_ARCHIVE = ROOT / "archive" / "rejected_features"
REPORT = ROOT / "cleanup_execution_report.md"

REJECTED_FAMILIES = {
    "democracy": ("democracy",),
    "freedom": ("freedom",),
    "happiness": ("happiness",),
    "jewish_share": ("jewish_share", "jewish share"),
    "jewish_rarity": ("jewish_rarity", "jewish rarity"),
    "non_jewish_probability": ("non_jewish_probability", "non-jewish probability", "non_jewish"),
}

APPROVED_FEATURE_DATASETS = [
    "data/features/gdp_pre_aliyah_features.csv",
    "data/features/gdp_pre_aliyah_features_harmonized.csv",
    "data/features/gdp_gap_features_harmonized.csv",
    "data/features/historical_gdp_features.csv",
    "data/features/israel_historical_gdp_maddison.csv",
    "data/features/jewish_community_pre_aliyah.csv",
    "data/features/antisemitism_pre_aliyah.csv",
    "data/processed/master_pre_aliyah_feature_dataset.csv",
    "all_features_by_id.csv.zip",
]

APPROVED_FEATURE_SCRIPTS = [
    "src/build_gdp_pre_aliyah_features.py",
    "src/build_historical_gdp_reconstruction.py",
    "src/rebuild_gdp_gap_historical_israel.py",
    "src/build_jewish_community_feature.py",
    "src/build_antisemitism_pre_aliyah.py",
    "src/build_master_analysis_dataset_1990_2022.py",
    "src/standardize_column_names_1990_2022.py",
    "src/pre_aliyah_pipeline.py",
    "src/build_passport_strength_final_visual.py",
    "src/build_passport_antisemitism_visual_section.py",
    "src/certify_master_dataset_1990_2022.py",
]

PROTECTED_ACTIVE_FILES = [
    "master_analysis_dataset_1990_2022_standardized.csv",
    "master_feature_dictionary.csv",
    *APPROVED_FEATURE_DATASETS,
    *APPROVED_FEATURE_SCRIPTS,
]


def read_inventory() -> list[dict[str, str]]:
    with INVENTORY.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def safe_move(src: Path, dest: Path) -> bool:
    if not src.exists():
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        stem = dest.stem
        suffix = dest.suffix
        counter = 2
        while dest.exists():
            dest = dest.with_name(f"{stem}__duplicate_{counter}{suffix}")
            counter += 1
    shutil.move(str(src), str(dest))
    return True


def rejected_family_for(rel: str) -> str | None:
    lower = rel.lower()
    for family, patterns in REJECTED_FAMILIES.items():
        if any(pattern in lower for pattern in patterns):
            return family
    return None


def should_not_move_rejected(rel: str) -> bool:
    # Keep raw/source inputs active unless they were classified as nonfinal artifacts.
    return rel.startswith("data/external/") or rel.startswith("data/raw/")


def workspace_files() -> list[Path]:
    return [p for p in ROOT.rglob("*") if p.is_file()]


def dir_size(path: Path) -> int:
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def fmt_size(num: int) -> str:
    units = ["B", "KB", "MB", "GB"]
    value = float(num)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{value:.1f} GB"


def main() -> None:
    inventory = read_inventory()
    archived = []
    rejected_archived = []
    deleted = []
    skipped = []

    CLEANUP_ARCHIVE.mkdir(parents=True, exist_ok=True)
    REJECTED_ARCHIVE.mkdir(parents=True, exist_ok=True)

    # Move rejected feature-family artifacts first, including manual-review items,
    # while leaving raw/external source active.
    for row in inventory:
        rel = row["file_path"]
        if row["category"] == "DELETE":
            continue
        family = rejected_family_for(rel)
        if not family or should_not_move_rejected(rel):
            continue
        src = ROOT / rel
        dest = REJECTED_ARCHIVE / family / rel
        if safe_move(src, dest):
            rejected_archived.append(rel)
        else:
            skipped.append((rel, "rejected_source_missing"))

    # Move ordinary ARCHIVE recommendations that were not routed to rejected features.
    for row in inventory:
        if row["category"] != "ARCHIVE":
            continue
        rel = row["file_path"]
        if rel in rejected_archived:
            continue
        src = ROOT / rel
        dest = CLEANUP_ARCHIVE / rel
        if safe_move(src, dest):
            archived.append(rel)
        else:
            skipped.append((rel, "archive_source_missing"))

    # Delete only approved generated detritus: .DS_Store and Python bytecode/cache files.
    for path in list(workspace_files()):
        rel = path.relative_to(ROOT).as_posix()
        if path.name == ".DS_Store" or path.suffix == ".pyc":
            path.unlink()
            deleted.append(rel)

    for pycache in sorted((p for p in ROOT.rglob("__pycache__") if p.is_dir()), reverse=True):
        rel = pycache.relative_to(ROOT).as_posix()
        if any(pycache.iterdir()):
            skipped.append((rel, "pycache_not_empty_after_pyc_delete"))
        else:
            pycache.rmdir()
            deleted.append(rel + "/")

    files_after = workspace_files()
    counts_after = Counter()
    for path in files_after:
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith("archive/cleanup_2026_06_05/"):
            counts_after["archived_cleanup_files"] += 1
        elif rel.startswith("archive/rejected_features/"):
            counts_after["archived_rejected_files"] += 1
        else:
            counts_after["active_kept_files"] += 1

    protected_status = {rel: (ROOT / rel).exists() for rel in PROTECTED_ACTIVE_FILES}
    approved_dataset_status = {rel: (ROOT / rel).exists() for rel in APPROVED_FEATURE_DATASETS}
    approved_script_status = {rel: (ROOT / rel).exists() for rel in APPROVED_FEATURE_SCRIPTS}

    rejected_by_family = Counter()
    for rel in rejected_archived:
        family = rejected_family_for(rel) or "unknown"
        rejected_by_family[family] += 1

    report = f"""# Cleanup Execution Report

Executed: {datetime.now().isoformat(timespec="seconds")}

## Actions Performed

- Created archive folder: `archive/cleanup_2026_06_05/`
- Created rejected-feature archive: `archive/rejected_features/`
- Moved files classified as `ARCHIVE` into `archive/cleanup_2026_06_05/` while preserving relative paths.
- Moved rejected feature-family artifacts into `archive/rejected_features/<family>/` while preserving relative paths.
- Deleted only `.DS_Store`, `.pyc`, and empty `__pycache__` directories.

## Counts

| Metric | Count |
| --- | ---: |
| Files archived to cleanup folder | {len(archived):,} |
| Files archived to rejected features | {len(rejected_archived):,} |
| Total files archived | {len(archived) + len(rejected_archived):,} |
| Files/directories deleted | {len(deleted):,} |
| Active files kept after cleanup | {counts_after['active_kept_files']:,} |

## Final Project Size

- Active project size excluding `archive/`: `{fmt_size(sum(p.stat().st_size for p in files_after if not p.relative_to(ROOT).as_posix().startswith('archive/')))}`
- Total project size including `archive/`: `{fmt_size(dir_size(ROOT))}`

## Rejected Feature Archive Counts

{chr(10).join(f'- `{family}`: {count:,} files' for family, count in sorted(rejected_by_family.items())) or '- None'}

## Required Asset Validation

| Required asset | Exists |
| --- | --- |
| `master_analysis_dataset_1990_2022_standardized.csv` | {protected_status['master_analysis_dataset_1990_2022_standardized.csv']} |
| `master_feature_dictionary.csv` | {protected_status['master_feature_dictionary.csv']} |
| All approved feature datasets | {all(approved_dataset_status.values())} |
| All approved feature-generation/build scripts | {all(approved_script_status.values())} |

## Approved Feature Dataset Checks

{chr(10).join(f'- `{rel}`: {"present" if exists else "MISSING"}' for rel, exists in approved_dataset_status.items())}

## Approved Script Checks

{chr(10).join(f'- `{rel}`: {"present" if exists else "MISSING"}' for rel, exists in approved_script_status.items())}

## Deleted Items

{chr(10).join(f'- `{rel}`' for rel in deleted) if deleted else '- None'}

## Skipped Items

{chr(10).join(f'- `{rel}`: {reason}' for rel, reason in skipped) if skipped else '- None'}

## Final Status

The active project directory now retains the final modeling dataset, approved feature tables, approved post-Aliyah feature dataset, raw/source datasets, mapping tables, config files, production scripts, feature-generation scripts, and feature dictionaries.

The project is ready to proceed to Correlation & Feature Redundancy Analysis.
"""
    REPORT.write_text(report, encoding="utf-8")

    print(f"Archived to cleanup: {len(archived)}")
    print(f"Archived rejected features: {len(rejected_archived)}")
    print(f"Deleted files/directories: {len(deleted)}")
    print(f"Active files kept: {counts_after['active_kept_files']}")
    print(f"Active project size excluding archive: {fmt_size(sum(p.stat().st_size for p in files_after if not p.relative_to(ROOT).as_posix().startswith('archive/')))}")
    print(f"Wrote {REPORT.name}")
    if not all(protected_status.values()):
        missing = [rel for rel, exists in protected_status.items() if not exists]
        raise SystemExit(f"Protected assets missing after cleanup: {missing}")


if __name__ == "__main__":
    main()
