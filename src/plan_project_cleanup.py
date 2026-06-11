from __future__ import annotations

import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT_INVENTORY = ROOT / "project_cleanup_inventory.csv"
OUT_RECOMMENDATIONS = ROOT / "project_cleanup_recommendations.md"


FINAL_ACTIVE_FILES = {
    "master_analysis_dataset_1990_2022_standardized.csv",
    "master_feature_dictionary.csv",
    "column_name_translation_dictionary.csv",
    "project_cleanup_inventory.csv",
    "project_cleanup_recommendations.md",
}

ROOT_ARCHIVE_CANDIDATES = {
    "master_analysis_dataset_1990_2022.csv": "Older unstandardized master dataset; superseded for active modeling by standardized master.",
    "master_dataset_quality_report.csv": "Older/full-population quality report superseded by 1990-2022 artifacts.",
    "master_feature_coverage_summary.csv": "Older/full-population coverage report superseded by 1990-2022 and cleanup inventory.",
    "master_dataset_build_log.md": "Older/full-population build log superseded by 1990-2022 build log.",
    "feature_merge_inventory.csv": "Obsolete merge inventory from earlier master build.",
    "cohort_integrity_audit.csv": "Intermediate cohort audit output.",
    "cohort_integrity_report.md": "Intermediate cohort audit report.",
    "merge_integrity_audit.md": "Certification audit output; preserve but remove from active modeling root after approval.",
    "merge_integrity_summary.csv": "Certification audit output; preserve but remove from active modeling root after approval.",
    "feature_merge_integrity.csv": "Certification audit output; preserve but remove from active modeling root after approval.",
    "random_merge_validation.csv": "Certification audit output; preserve but remove from active modeling root after approval.",
    "column_standardization_report.md": "Column-standardization audit report; preserve with audit artifacts after approval.",
}

ROOT_KEEP_SUPPORT = {
    "master_dataset_build_log_1990_2022.md": "Final 1990-2022 master dataset build log.",
    "master_dataset_quality_report_1990_2022.csv": "Final 1990-2022 master quality report.",
    "master_feature_coverage_summary_1990_2022.csv": "Final 1990-2022 feature coverage summary.",
    "all_features_by_id.csv.zip": "Approved post-Aliyah feature dataset used in production merge.",
    "all_features_by_id_metadata.md": "Metadata for approved post-Aliyah feature dataset.",
}

APPROVED_FEATURE_KEYWORDS = (
    "gdp",
    "gdp_gap",
    "passport",
    "jewish_community",
    "antisemitism",
)

NON_APPROVED_REVIEW_KEYWORDS = (
    "democracy",
    "happiness",
    "non_jewish",
    "jewish_share",
    "jewish_rarity",
)

PRODUCTION_DATA_DIRS = (
    "data/raw/",
    "data/gdp/",
    "data/jewish_population/",
    "data/passport_power/",
    "data/external/",
    "data/mappings/",
    "config/",
)

PRODUCTION_FEATURE_FILES = {
    "data/features/gdp_pre_aliyah_features.csv",
    "data/features/gdp_pre_aliyah_features_harmonized.csv",
    "data/features/gdp_gap_features_harmonized.csv",
    "data/features/historical_gdp_features.csv",
    "data/features/israel_historical_gdp_maddison.csv",
    "data/features/jewish_community_pre_aliyah.csv",
    "data/features/antisemitism_pre_aliyah.csv",
    "data/processed/master_pre_aliyah_feature_dataset.csv",
    "data/processed/immigrants_clean_pre_2023.csv",
    "data/unified_dataset.csv",
}

PRODUCTION_SCRIPT_PREFIXES = (
    "src/build_",
    "src/rebuild_",
    "src/pre_aliyah_pipeline.py",
    "src/apply_country_manual_review.py",
    "src/standardize_column_names_1990_2022.py",
    "src/certify_master_dataset_1990_2022.py",
    "src/plan_project_cleanup.py",
)

APPROVED_ASSET_DIRS = (
    "outputs/figures/pre_aliyah_gdp/",
    "outputs/figures/pre_aliyah_gdp_gap/",
    "outputs/figures/pre_aliyah_passport/",
    "outputs/figures/pre_aliyah_jewish_community/",
    "outputs/figures/pre_aliyah_antisemitism/",
    "outputs/figures/gdp_gap_validation/",
)

APPROVED_DOC_KEYWORDS = (
    "gdp",
    "passport",
    "jewish_community",
    "antisemitism",
    "pre_aliyah_feature_engineering_methodology",
    "final_feature_governance_review",
    "source_evaluation",
    "feature_source_review",
)


def classify(path: Path) -> tuple[str, str]:
    rel = path.relative_to(ROOT).as_posix()
    name = path.name
    suffix = path.suffix.lower()

    if rel in FINAL_ACTIVE_FILES:
        return "KEEP", "Final active modeling artifact or current cleanup output."

    if name == ".DS_Store":
        return "DELETE", "macOS metadata file; generated automatically and not needed for reproducibility."

    if "/__pycache__/" in f"/{rel}" or suffix == ".pyc":
        return "DELETE", "Python bytecode cache; generated automatically from source scripts."

    if rel.startswith("archive/"):
        return "KEEP", "Already archived historical artifact; leave in archive."

    if rel in ROOT_KEEP_SUPPORT:
        return "KEEP", ROOT_KEEP_SUPPORT[rel]

    if rel in ROOT_ARCHIVE_CANDIDATES:
        return "ARCHIVE", ROOT_ARCHIVE_CANDIDATES[rel]

    if rel in PRODUCTION_FEATURE_FILES:
        return "KEEP", "Production dataset used to build approved master/features."

    if rel.startswith(PRODUCTION_DATA_DIRS):
        return "KEEP", "Source/config/mapping data needed for reproducibility or approved feature generation."

    if rel.startswith("data/features/"):
        if any(key in rel for key in APPROVED_FEATURE_KEYWORDS):
            return "KEEP", "Approved pre-Aliyah feature dataset or feature-generation asset."
        return "REVIEW_MANUALLY", "Feature table not currently in approved final master; confirm thesis relevance before archiving."

    if rel.startswith("src/"):
        if rel.endswith(".py") and rel.startswith(PRODUCTION_SCRIPT_PREFIXES):
            return "KEEP", "Feature-generation, build, merge, standardization, or certification script."
        if rel.endswith(".py") and any(key in rel for key in APPROVED_FEATURE_KEYWORDS):
            return "KEEP", "Approved feature audit/build support script; preserve feature-generation asset."
        if rel.endswith(".py") and rel.startswith("src/audit_"):
            return "ARCHIVE", "Audit script from iterative validation; preserve outside active workspace if not rerun regularly."
        if rel.endswith(".py") and rel.startswith(("src/analyze_", "src/assess_", "src/finalize_", "src/write_")):
            if any(key in rel for key in NON_APPROVED_REVIEW_KEYWORDS):
                return "REVIEW_MANUALLY", "Analysis script for non-approved or appendix feature; review before archiving."
            return "ARCHIVE", "Exploratory/assessment script; preserve but remove from active source set if stable."
        return "REVIEW_MANUALLY", "Script role is unclear from filename; review before cleanup action."

    if rel.startswith(APPROVED_ASSET_DIRS):
        return "KEEP", "Approved feature visualization/asset explicitly protected by cleanup requirements."

    if rel.startswith("outputs/"):
        if name == ".DS_Store":
            return "DELETE", "macOS metadata file; generated automatically and not needed for reproducibility."
        if any(key in rel for key in NON_APPROVED_REVIEW_KEYWORDS):
            return "REVIEW_MANUALLY", "Visualization for non-approved or appendix feature; review before archiving."
        return "ARCHIVE", "Generated visualization output; preserve outside active workspace if not required for modeling."

    if rel.startswith("docs/"):
        if any(key in rel for key in APPROVED_DOC_KEYWORDS):
            return "KEEP", "Documentation for approved feature methodology/source governance."
        if any(key in rel for key in NON_APPROVED_REVIEW_KEYWORDS):
            return "REVIEW_MANUALLY", "Documentation for non-approved or appendix feature; confirm thesis narrative need."
        return "ARCHIVE", "Historical source evaluation or investigation memo; preserve outside active workspace."

    if rel.startswith("data/processed/"):
        if rel in PRODUCTION_FEATURE_FILES:
            return "KEEP", "Production processed table used by master build."
        if any(key in rel for key in APPROVED_FEATURE_KEYWORDS):
            return "ARCHIVE", "Intermediate validation/investigation output for an approved feature; preserve for reproducibility."
        if any(key in rel for key in NON_APPROVED_REVIEW_KEYWORDS):
            return "REVIEW_MANUALLY", "Processed artifact for non-approved or appendix feature; review before archiving."
        return "ARCHIVE", "Intermediate processed validation/debugging artifact."

    if suffix in {".csv", ".md", ".json", ".png"}:
        return "ARCHIVE", "Generated project artifact not marked as active final input/output."

    return "REVIEW_MANUALLY", "Unrecognized file type or role; review before cleanup action."


def file_type(path: Path) -> str:
    if path.name == ".DS_Store":
        return "macos_metadata"
    if path.suffix:
        return path.suffix.lower().lstrip(".")
    return "no_extension"


def main() -> None:
    rows = []
    for path in sorted(p for p in ROOT.rglob("*") if p.is_file()):
        rel = path.relative_to(ROOT).as_posix()
        if rel in {OUT_INVENTORY.name, OUT_RECOMMENDATIONS.name}:
            # Include existing cleanup outputs if rerunning; they are final outputs for this task.
            category, reason = "KEEP", "Current cleanup-plan output."
        else:
            category, reason = classify(path)
        rows.append(
            {
                "file_path": rel,
                "file_type": file_type(path),
                "size": path.stat().st_size,
                "category": category,
                "reason": reason,
            }
        )

    with OUT_INVENTORY.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["file_path", "file_type", "size", "category", "reason"])
        writer.writeheader()
        writer.writerows(rows)

    counts = Counter(row["category"] for row in rows)
    sizes = defaultdict(int)
    for row in rows:
        sizes[row["category"]] += row["size"]

    by_category = defaultdict(list)
    for row in rows:
        by_category[row["category"]].append(row)

    def fmt_size(num: int) -> str:
        units = ["B", "KB", "MB", "GB"]
        value = float(num)
        for unit in units:
            if value < 1024 or unit == units[-1]:
                return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
            value /= 1024
        return f"{value:.1f} GB"

    def section(category: str, limit: int | None = None) -> str:
        items = by_category.get(category, [])
        if not items:
            return "_None._"
        shown = items if limit is None else items[:limit]
        lines = [f"- `{row['file_path']}` ({fmt_size(row['size'])}): {row['reason']}" for row in shown]
        if limit is not None and len(items) > limit:
            lines.append(f"- ... {len(items) - limit} more listed in `{OUT_INVENTORY.name}`")
        return "\n".join(lines)

    top_archive = sorted(by_category.get("ARCHIVE", []), key=lambda r: r["size"], reverse=True)[:12]
    top_review = sorted(by_category.get("REVIEW_MANUALLY", []), key=lambda r: r["size"], reverse=True)[:12]
    top_delete = sorted(by_category.get("DELETE", []), key=lambda r: r["size"], reverse=True)

    md = f"""# Project Cleanup Recommendations

Generated: {datetime.now().isoformat(timespec="seconds")}

This is a dry-run cleanup plan only. No files were moved or deleted.

## Summary

| Category | Files | Total size |
| --- | ---: | ---: |
| KEEP | {counts['KEEP']:,} | {fmt_size(sizes['KEEP'])} |
| ARCHIVE | {counts['ARCHIVE']:,} | {fmt_size(sizes['ARCHIVE'])} |
| DELETE | {counts['DELETE']:,} | {fmt_size(sizes['DELETE'])} |
| REVIEW_MANUALLY | {counts['REVIEW_MANUALLY']:,} | {fmt_size(sizes['REVIEW_MANUALLY'])} |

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

Full list is in `{OUT_INVENTORY.name}`. Representative active/reproducibility files:

{section('KEEP', limit=40)}

## Files To Archive

These should be moved under `archive/` only after approval. Largest/highest-impact archive candidates:

{chr(10).join(f"- `{row['file_path']}` ({fmt_size(row['size'])}): {row['reason']}" for row in top_archive) if top_archive else '_None._'}

## Files Safe To Delete

These are generated caches or OS metadata and can be deleted after approval:

{chr(10).join(f"- `{row['file_path']}` ({fmt_size(row['size'])}): {row['reason']}" for row in top_delete) if top_delete else '_None._'}

## Files Requiring Manual Review

These are not recommended for automatic deletion. Most are non-approved or appendix feature artifacts that may still support thesis narrative decisions:

{chr(10).join(f"- `{row['file_path']}` ({fmt_size(row['size'])}): {row['reason']}" for row in top_review) if top_review else '_None._'}

## Recommended Next Step

After you approve, run a separate cleanup execution pass that:

1. Creates an archive subfolder such as `archive/cleanup_2026_06_05/`.
2. Moves all `ARCHIVE` files there while preserving relative paths.
3. Deletes only `DELETE` files.
4. Leaves `KEEP` and `REVIEW_MANUALLY` untouched.

No cleanup execution has been performed yet.
"""
    OUT_RECOMMENDATIONS.write_text(md, encoding="utf-8")

    print(f"Wrote {OUT_INVENTORY.name}")
    print(f"Wrote {OUT_RECOMMENDATIONS.name}")
    for category in ["KEEP", "ARCHIVE", "DELETE", "REVIEW_MANUALLY"]:
        print(f"{category}: {counts[category]} files, {fmt_size(sizes[category])}")


if __name__ == "__main__":
    main()
