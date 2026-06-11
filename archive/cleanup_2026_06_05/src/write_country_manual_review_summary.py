from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


TOTAL_UNRESOLVED_BEFORE_REVIEW = 83


def write_summary(crosswalk_path: Path, immigrants_path: Path, output_path: Path) -> pd.DataFrame:
    crosswalk = pd.read_csv(crosswalk_path, keep_default_na=False)
    immigrants = pd.read_csv(immigrants_path, usecols=["ארץ מוצא"], low_memory=False)
    total_rows = len(immigrants)

    counts = (
        immigrants["ארץ מוצא"]
        .value_counts(dropna=False)
        .rename_axis("origin_country_raw")
        .reset_index(name="immigrant_rows")
    )
    reviewed = crosswalk.merge(counts, on="origin_country_raw", how="left")
    reviewed["immigrant_rows"] = reviewed["immigrant_rows"].fillna(0).astype(int)
    reviewed["pct_total_dataset"] = reviewed["immigrant_rows"] / total_rows * 100
    reviewed["manual_review_required"] = reviewed["manual_review_required"].astype(bool)

    unresolved = reviewed.loc[reviewed["manual_review_required"]].copy()
    resolved_manual = reviewed.loc[
        reviewed["matching_method"].astype(str).str.startswith("manual_review")
        & ~reviewed["manual_review_required"]
    ]

    summary_rows = [
        {
            "row_type": "summary",
            "metric": "total_unresolved_before_review",
            "value": TOTAL_UNRESOLVED_BEFORE_REVIEW,
            "immigrant_rows": int(
                reviewed.loc[
                    reviewed["matching_method"].astype(str).str.startswith("manual_review"),
                    "immigrant_rows",
                ].sum()
            ),
            "pct_total_dataset": reviewed.loc[
                reviewed["matching_method"].astype(str).str.startswith("manual_review"),
                "immigrant_rows",
            ].sum()
            / total_rows
            * 100,
            "origin_country_raw": "",
            "review_category": "",
            "mapping_status": "",
            "recommended_action": "",
            "notes": "",
        },
        {
            "row_type": "summary",
            "metric": "resolved_to_iso3_after_manual_review",
            "value": int(len(resolved_manual)),
            "immigrant_rows": int(resolved_manual["immigrant_rows"].sum()),
            "pct_total_dataset": resolved_manual["immigrant_rows"].sum() / total_rows * 100,
            "origin_country_raw": "",
            "review_category": "",
            "mapping_status": "",
            "recommended_action": "",
            "notes": "",
        },
        {
            "row_type": "summary",
            "metric": "remaining_unresolved_labels",
            "value": int(len(unresolved)),
            "immigrant_rows": int(unresolved["immigrant_rows"].sum()),
            "pct_total_dataset": unresolved["immigrant_rows"].sum() / total_rows * 100,
            "origin_country_raw": "",
            "review_category": "",
            "mapping_status": "",
            "recommended_action": "",
            "notes": "",
        },
    ]

    for category, metric in [
        ("historical_country", "historical_countries_left_unresolved"),
        ("aggregate_region", "aggregate_regions_left_unresolved"),
        ("disputed_or_non_standard_area", "non_standard_areas_left_unresolved"),
        ("unknown_or_unclear", "unknown_unclear_values_left_unresolved"),
    ]:
        subset = unresolved.loc[unresolved["review_category"].eq(category)]
        summary_rows.append(
            {
                "row_type": "summary",
                "metric": metric,
                "value": int(len(subset)),
                "immigrant_rows": int(subset["immigrant_rows"].sum()),
                "pct_total_dataset": subset["immigrant_rows"].sum() / total_rows * 100,
                "origin_country_raw": "",
                "review_category": category,
                "mapping_status": "",
                "recommended_action": "",
                "notes": "",
            }
        )

    detail = unresolved[
        [
            "origin_country_raw",
            "review_category",
            "mapping_status",
            "recommended_action",
            "immigrant_rows",
            "pct_total_dataset",
            "notes",
        ]
    ].copy()
    detail.insert(0, "row_type", "unresolved_detail")
    detail.insert(1, "metric", "unresolved_origin_country_value")
    detail.insert(2, "value", "")

    summary = pd.concat([pd.DataFrame(summary_rows), detail], ignore_index=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(output_path, index=False)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--crosswalk", default="data/mappings/origin_country_to_iso3.csv")
    parser.add_argument("--immigrants", default="data/processed/immigrants_clean_pre_2023.csv")
    parser.add_argument(
        "--output", default="data/processed/country_crosswalk_manual_review_summary.csv"
    )
    args = parser.parse_args()
    summary = write_summary(Path(args.crosswalk), Path(args.immigrants), Path(args.output))
    print(summary.head(8).to_string(index=False))


if __name__ == "__main__":
    main()
