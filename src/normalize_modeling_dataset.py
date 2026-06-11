from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "master_analysis_dataset_1990_2022_standardized.csv"
OUTPUT = ROOT / "master_analysis_dataset_1990_2022_standardized_normalized.csv"
SUMMARY = ROOT / "normalization_summary.csv"
REPORT = ROOT / "normalization_report.md"

REQUESTED_FEATURES = [
    "age_at_aliyah",
    "implied_employability_score",
    "gdp_gap_ratio",
    "passport_strength_score",
    "antisemitism_score",
    "jewish_population_log",
    "inflation_pct_at_aliyah",
    "unemployment_pct_at_aliyah",
    "mean_service_typicality_filled",
    "num_services_used",
]

INTENTIONALLY_UNCHANGED_EXAMPLES = [
    "immigrant_id",
    "aliyah_year",
    "leave_year",
    "left_israel_original",
    "original_leave_year",
    "binary service-use flags",
    "categorical variables",
    "administrative/source fields",
    "survival/date/year variables",
]

CHUNK_SIZE = 100_000


def existing_normalization_features() -> list[str]:
    header = pd.read_csv(INPUT, nrows=0).columns.tolist()
    return [feature for feature in REQUESTED_FEATURES if feature in header]


def compute_stats(features: list[str]) -> pd.DataFrame:
    accum = {
        feature: {"count": 0, "sum": 0.0, "sum_sq": 0.0}
        for feature in features
    }
    for chunk in pd.read_csv(INPUT, usecols=features, chunksize=CHUNK_SIZE, low_memory=False):
        for feature in features:
            values = pd.to_numeric(chunk[feature], errors="coerce").dropna().to_numpy(dtype="float64")
            accum[feature]["count"] += len(values)
            accum[feature]["sum"] += float(values.sum())
            accum[feature]["sum_sq"] += float(np.square(values).sum())

    rows = []
    for feature in features:
        item = accum[feature]
        mean = item["sum"] / item["count"]
        variance = item["sum_sq"] / item["count"] - mean**2
        variance = max(variance, 0.0)
        std = float(np.sqrt(variance))
        rows.append(
            {
                "feature": feature,
                "non_missing_count": item["count"],
                "original_mean": mean,
                "original_std": std,
            }
        )
    return pd.DataFrame(rows)


def write_normalized_dataset(stats: pd.DataFrame) -> None:
    mean_map = stats.set_index("feature")["original_mean"].to_dict()
    std_map = stats.set_index("feature")["original_std"].to_dict()
    first = True
    for chunk in pd.read_csv(INPUT, chunksize=CHUNK_SIZE, low_memory=False):
        for feature, mean in mean_map.items():
            std = std_map[feature]
            if std == 0 or np.isnan(std):
                continue
            chunk[feature] = (pd.to_numeric(chunk[feature], errors="coerce") - mean) / std
        chunk.to_csv(OUTPUT, index=False, mode="w" if first else "a", header=first)
        first = False


def validate(stats: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    accum = {
        feature: {"count": 0, "sum": 0.0, "sum_sq": 0.0}
        for feature in features
    }
    for chunk in pd.read_csv(OUTPUT, usecols=features, chunksize=CHUNK_SIZE, low_memory=False):
        for feature in features:
            values = pd.to_numeric(chunk[feature], errors="coerce").dropna().to_numpy(dtype="float64")
            accum[feature]["count"] += len(values)
            accum[feature]["sum"] += float(values.sum())
            accum[feature]["sum_sq"] += float(np.square(values).sum())

    rows = []
    original = stats.set_index("feature").to_dict("index")
    for feature in features:
        item = accum[feature]
        mean = item["sum"] / item["count"]
        variance = item["sum_sq"] / item["count"] - mean**2
        variance = max(variance, 0.0)
        std = float(np.sqrt(variance))
        rows.append(
            {
                "feature": feature,
                "original_mean": original[feature]["original_mean"],
                "original_std": original[feature]["original_std"],
                "normalized_mean": mean,
                "normalized_std": std,
            }
        )
    summary = pd.DataFrame(rows)
    summary.to_csv(SUMMARY, index=False)
    return summary


def count_rows(path: Path) -> int:
    with path.open("rb") as fh:
        return sum(1 for _ in fh) - 1


def write_report(features: list[str], summary: pd.DataFrame) -> None:
    input_rows = count_rows(INPUT)
    output_rows = count_rows(OUTPUT)
    validation_pass = bool(
        np.allclose(summary["normalized_mean"].to_numpy(), 0, atol=1e-10)
        and np.allclose(summary["normalized_std"].to_numpy(), 1, atol=1e-10)
        and input_rows == output_rows
    )
    missing_requested = [feature for feature in REQUESTED_FEATURES if feature not in features]

    md = f"""# Normalization Report

Generated: {datetime.now().isoformat(timespec="seconds")}

Input dataset: `{INPUT.name}`

Output dataset: `{OUTPUT.name}`

## Method

Z-score standardization was applied only to approved continuous modeling features:

`z = (x - mean) / std`

Population standard deviation (`ddof = 0`) was used consistently for transformation and validation. Missing values were preserved as missing.

## Row Validation

- Input rows: `{input_rows:,}`
- Output rows: `{output_rows:,}`
- Row count preserved: `{input_rows == output_rows}`

## Features Normalized

{chr(10).join(f'- `{feature}`' for feature in features)}

## Requested Features Not Found

{chr(10).join(f'- `{feature}`' for feature in missing_requested) if missing_requested else '- None'}

## Intentionally Left Unchanged

{chr(10).join(f'- {item}' for item in INTENTIONALLY_UNCHANGED_EXAMPLES)}

## Validation Summary

Full validation table: `{SUMMARY.name}`

- Normalized means approximately zero: `{np.allclose(summary['normalized_mean'].to_numpy(), 0, atol=1e-10)}`
- Normalized standard deviations approximately one: `{np.allclose(summary['normalized_std'].to_numpy(), 1, atol=1e-10)}`
- Validation passed: `{validation_pass}`

## Modeling Recommendation

1. Which features were normalized?

{chr(10).join(f'- `{feature}`' for feature in features)}

2. Which features were intentionally left unchanged?

ID fields, categorical variables, binary service flags, administrative/source fields, outcome variables, date/year variables, and survival variables were intentionally left unchanged.

3. Is the normalized dataset now recommended for Propensity Score Modeling?

Yes. Use `{OUTPUT.name}` for propensity score modeling when continuous covariates should be on comparable scales.

4. Is the normalized dataset now recommended for Hazard Modeling?

Yes. Use `{OUTPUT.name}` for hazard modeling when continuous covariates should be on comparable scales.
"""
    REPORT.write_text(md, encoding="utf-8")


def main() -> None:
    features = existing_normalization_features()
    if not features:
        raise ValueError("None of the requested normalization features were found.")
    stats = compute_stats(features)
    write_normalized_dataset(stats)
    summary = validate(stats, features)
    write_report(features, summary)
    print(f"Wrote {OUTPUT.name}")
    print(f"Wrote {SUMMARY.name}")
    print(f"Wrote {REPORT.name}")
    print(f"Normalized features: {len(features)}")


if __name__ == "__main__":
    main()
