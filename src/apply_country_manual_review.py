from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


REVIEW_COLUMNS = [
    "review_category",
    "mapping_status",
    "matching_method",
    "match_confidence",
    "manual_review_required",
    "recommended_action",
    "notes",
]


def apply_manual_review(crosswalk_path: Path, decisions_path: Path, output_path: Path) -> pd.DataFrame:
    crosswalk = pd.read_csv(crosswalk_path)
    decisions = pd.read_csv(decisions_path, keep_default_na=False)

    if decisions["origin_country_raw"].duplicated().any():
        duplicates = decisions.loc[
            decisions["origin_country_raw"].duplicated(), "origin_country_raw"
        ].tolist()
        raise ValueError(f"Duplicate manual-review decisions: {duplicates}")

    for col in ["review_category", "mapping_status", "recommended_action"]:
        if col not in crosswalk.columns:
            crosswalk[col] = ""

    for col in ["origin_country_iso3", *REVIEW_COLUMNS]:
        if col in crosswalk.columns:
            crosswalk[col] = crosswalk[col].astype("object")

    reviewed = crosswalk.merge(
        decisions,
        on="origin_country_raw",
        how="left",
        suffixes=("", "_reviewed"),
        validate="one_to_one",
    )

    has_review = reviewed["mapping_status_reviewed"].notna()
    for col in [
        "origin_country_iso3",
        "review_category",
        "mapping_status",
        "matching_method",
        "match_confidence",
        "recommended_action",
        "notes",
    ]:
        reviewed_col = f"{col}_reviewed"
        if reviewed_col in reviewed.columns:
            reviewed.loc[has_review, col] = reviewed.loc[has_review, reviewed_col]
    reviewed.loc[has_review, "manual_review_required"] = reviewed.loc[
        has_review, "manual_review_required_reviewed"
    ].map({"True": True, "False": False, True: True, False: False})

    automatic = ~has_review
    reviewed.loc[automatic, "review_category"] = "direct_country_match"
    reviewed.loc[automatic, "mapping_status"] = "resolved_iso3"
    reviewed.loc[automatic, "recommended_action"] = "use_iso3_for_external_join"

    output_cols = [
        "origin_country_raw",
        "origin_country_clean",
        "origin_country_iso3",
        "review_category",
        "mapping_status",
        "matching_method",
        "match_confidence",
        "manual_review_required",
        "recommended_action",
        "notes",
    ]
    output = reviewed[output_cols].copy()
    output["origin_country_iso3"] = output["origin_country_iso3"].fillna("")
    output["manual_review_required"] = output["manual_review_required"].astype(str).map(
        {"True": True, "False": False, "true": True, "false": False}
    )
    output.to_csv(output_path, index=False)
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--crosswalk", default="data/mappings/origin_country_to_iso3.csv")
    parser.add_argument(
        "--decisions", default="data/mappings/origin_country_manual_review_decisions.csv"
    )
    parser.add_argument("--output", default="data/mappings/origin_country_to_iso3.csv")
    args = parser.parse_args()
    output = apply_manual_review(Path(args.crosswalk), Path(args.decisions), Path(args.output))
    print(
        {
            "rows": len(output),
            "resolved_iso3": int(output["origin_country_iso3"].ne("").sum()),
            "manual_review_required": int(output["manual_review_required"].sum()),
        }
    )


if __name__ == "__main__":
    main()
