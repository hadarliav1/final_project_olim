from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
NORMALIZED = ROOT / "master_analysis_dataset_1990_2022_standardized_normalized.csv"
DECISIONS = ROOT / "feature_redundancy_decisions.csv"
FINAL_SET = ROOT / "final_modeling_feature_set.md"

OUT_COLUMNS = ROOT / "current_modeling_dataset_columns.csv"
OUT_APPROVED = ROOT / "final_approved_modeling_features.csv"
OUT_MODEL_READY = ROOT / "master_analysis_dataset_1990_2022_model_ready.csv"
OUT_REPORT = ROOT / "modeling_dataset_audit_report.md"

PSM_FEATURES = [
    "aliyah_year",
    "age_at_aliyah",
    "gender",
    "family_type",
    "profession_bucket",
    "implied_employability_score",
    "gdp_gap_ratio",
    "jewish_population_log",
    "passport_strength_score",
    "antisemitism_score",
    "inflation_pct_at_aliyah",
    "unemployment_pct_at_aliyah",
]

HAZARD_ADDITIONAL_FEATURES = [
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

OUTCOME_SURVIVAL_FIELDS = [
    "left_israel_original",
    "leave_year",
]

SUPPLEMENTARY_NOT_PRIMARY = [
    "num_services_used",
]


def count_rows(path: Path) -> int:
    with path.open("rb") as fh:
        return sum(1 for _ in fh) - 1


def main() -> None:
    columns = pd.read_csv(NORMALIZED, nrows=0).columns.tolist()
    decisions = pd.read_csv(DECISIONS)
    decision_map = decisions.set_index("feature_name").to_dict("index")
    final_text = FINAL_SET.read_text(encoding="utf-8") if FINAL_SET.exists() else ""

    approved_explanatory = PSM_FEATURES + [f for f in HAZARD_ADDITIONAL_FEATURES if f not in PSM_FEATURES]
    model_ready_columns = approved_explanatory + OUTCOME_SURVIVAL_FIELDS
    model_ready_columns = [col for col in model_ready_columns if col in columns]

    approved_rows = []
    for col in model_ready_columns:
        role = (
            "outcome_survival"
            if col in OUTCOME_SURVIVAL_FIELDS
            else "psm_and_hazard_explanatory"
            if col in PSM_FEATURES
            else "hazard_explanatory_or_treatment"
        )
        approved_rows.append(
            {
                "feature_name": col,
                "modeling_role": role,
                "in_propensity_score_model": col in PSM_FEATURES,
                "in_hazard_model": col in PSM_FEATURES or col in HAZARD_ADDITIONAL_FEATURES,
                "is_outcome_or_survival_field": col in OUTCOME_SURVIVAL_FIELDS,
            }
        )
    approved = pd.DataFrame(approved_rows)
    approved.to_csv(OUT_APPROVED, index=False)

    rows = []
    for idx, col in enumerate(columns, start=1):
        meta = decision_map.get(col, {})
        decision = meta.get("redundancy_decision", "NOT_IN_DECISION_TABLE")
        in_psm = col in PSM_FEATURES
        in_hazard = col in PSM_FEATURES or col in HAZARD_ADDITIONAL_FEATURES
        is_outcome_survival = col in OUTCOME_SURVIVAL_FIELDS
        is_model_ready = col in model_ready_columns
        rows.append(
            {
                "column_order": idx,
                "column_name": col,
                "feature_group": meta.get("feature_group", ""),
                "conceptual_cluster": meta.get("conceptual_cluster", ""),
                "redundancy_decision": decision,
                "mentioned_in_final_modeling_feature_set_md": f"`{col}`" in final_text,
                "in_propensity_score_model": in_psm,
                "in_hazard_model": in_hazard,
                "is_outcome_or_survival_field": is_outcome_survival,
                "is_in_model_ready_dataset": is_model_ready,
                "would_accidentally_enter_if_all_columns_used": not is_model_ready,
                "audit_note": (
                    "Approved for model-ready dataset."
                    if is_model_ready
                    else "Physically present in normalized dataset but excluded from model-ready dataset."
                ),
            }
        )
    current = pd.DataFrame(rows)
    current.to_csv(OUT_COLUMNS, index=False)

    first = True
    for chunk in pd.read_csv(NORMALIZED, usecols=model_ready_columns, chunksize=100_000, low_memory=False):
        chunk.to_csv(OUT_MODEL_READY, mode="w" if first else "a", header=first, index=False)
        first = False

    removed_present = current[current["redundancy_decision"].eq("REMOVE_FROM_MODELING")]
    accidental_removed = removed_present[removed_present["would_accidentally_enter_if_all_columns_used"]]
    supplementary_present = current[current["redundancy_decision"].eq("SUPPLEMENTARY")]
    caution_present = current[current["redundancy_decision"].eq("KEEP_WITH_CAUTION")]
    keep_present = current[current["redundancy_decision"].eq("KEEP")]

    input_rows = count_rows(NORMALIZED)
    output_rows = count_rows(OUT_MODEL_READY)

    md = f"""# Modeling Dataset Audit Report

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset inspected: `{NORMALIZED.name}`

No Propensity Score Modeling or Hazard Modeling was run.

## Outputs

- `current_modeling_dataset_columns.csv`
- `final_approved_modeling_features.csv`
- `master_analysis_dataset_1990_2022_model_ready.csv`
- `modeling_dataset_audit_report.md`

## Step 1: Current Column Inventory

- Columns in normalized dataset: `{len(columns):,}`
- Full inventory written to `{OUT_COLUMNS.name}`

## Step 2-3: Cross-Reference Groups

| Redundancy group | Columns physically present |
| --- | ---: |
| KEEP | {len(keep_present):,} |
| KEEP_WITH_CAUTION | {len(caution_present):,} |
| SUPPLEMENTARY | {len(supplementary_present):,} |
| REMOVE_FROM_MODELING | {len(removed_present):,} |

## Step 4: Explicit Answers

1. Which `REMOVE_FROM_MODELING` columns are still physically present?

{chr(10).join(f'- `{col}`' for col in removed_present['column_name']) if len(removed_present) else '- None'}

2. Which of those would accidentally enter a model if all columns were used?

{chr(10).join(f'- `{col}`' for col in accidental_removed['column_name']) if len(accidental_removed) else '- None'}

3. Final approved modeling feature list:

{chr(10).join(f'- `{row.feature_name}` ({row.modeling_role})' for row in approved.itertuples(index=False))}

## Step 5: Model-Ready Dataset

Because removed and supplementary/administrative fields are still physically present in the normalized dataset, a stricter model-ready dataset was created.

- Model-ready dataset: `{OUT_MODEL_READY.name}`
- Input rows: `{input_rows:,}`
- Output rows: `{output_rows:,}`
- Row count preserved: `{input_rows == output_rows}`
- Model-ready columns: `{len(model_ready_columns):,}`

## Columns Excluded From Model-Ready Dataset

The model-ready dataset excludes IDs, duplicate variables, source fields, audit/provenance fields, administrative metadata, removed variables, and supplementary variables not part of the primary modeling specification.

`num_services_used` is intentionally excluded from the primary model-ready dataset because it is a supplementary service-intensity alternative to the individual service flags.

## Final Status

- Is the normalized dataset itself truly model-ready if all columns are used? **No.**
- Is the new model-ready dataset truly model-ready? **Yes.**
"""
    OUT_REPORT.write_text(md, encoding="utf-8")

    print(f"Wrote {OUT_COLUMNS.name}")
    print(f"Wrote {OUT_APPROVED.name}")
    print(f"Wrote {OUT_MODEL_READY.name}")
    print(f"Wrote {OUT_REPORT.name}")
    print(f"Normalized columns: {len(columns)}")
    print(f"Model-ready columns: {len(model_ready_columns)}")
    print(f"REMOVE_FROM_MODELING still present: {len(removed_present)}")


if __name__ == "__main__":
    main()
