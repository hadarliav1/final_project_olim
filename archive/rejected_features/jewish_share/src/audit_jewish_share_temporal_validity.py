from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FEATURE = DATA / "features" / "non_jewish_probability_pre_aliyah.csv"
PROCESSED = DATA / "processed"
DOCS = ROOT / "docs"


MAJOR_ORIGINS = {
    'בריה"מ': "USSR",
    "רוסיה": "Russia",
    "אוקראינה": "Ukraine",
    "בלארוס": "Belarus",
    "צרפת": "France",
    'ארה"ב': "United States",
    "ארגנטינה": "Argentina",
    "קנדה": "Canada",
}


def assignment_method(row: pd.Series) -> str:
    if row["missing_flag"]:
        return "missing"
    method = str(row["jewish_community_reconstruction_method"])
    if method in {"historical_entity_direct", "historical_republic_direct", "historical_country_direct"}:
        return "historical country-year match"
    if method in {"historical_entity_direct_affiliated", "historical_entity_direct_estimate"}:
        return "historical entity mapping"
    if method == "direct_country_2020_estimate":
        return "country + aliyah year"
    if method == "direct_country_2020_estimate_post_aliyah":
        return "2020 snapshot approximation"
    if method.startswith("successor_state_territorial_approximation"):
        return "modern-country approximation"
    return "country-only approximation"


def temporal_bucket(year_gap: pd.Series) -> pd.Series:
    abs_gap = year_gap.abs()
    return np.select(
        [
            abs_gap.le(1),
            abs_gap.le(5),
            abs_gap.le(10),
            abs_gap.le(20),
            abs_gap.gt(20),
            abs_gap.isna(),
        ],
        [
            "within +/-1 year",
            "within +/-5 years",
            "within +/-10 years",
            "within +/-20 years",
            "20+ years away",
            "missing",
        ],
        default="missing",
    )


def main() -> None:
    PROCESSED.mkdir(exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    cols = [
        "immigrant_id",
        "origin_country",
        "origin_country_iso3",
        "aliyah_year",
        "jewish_share",
        "source_year_used",
        "jewish_community_reconstruction_method",
        "historical_entity_flag",
        "approximation_flag",
        "missing_flag",
        "temporal_alignment_flag",
    ]
    df = pd.read_csv(FEATURE, usecols=cols)
    df["assignment_method"] = df.apply(assignment_method, axis=1)
    df["source_year_gap"] = df["source_year_used"] - df["aliyah_year"]
    df["temporal_distance_bucket"] = temporal_bucket(df["source_year_gap"])

    total = len(df)
    method_table = (
        df.groupby("assignment_method")
        .size()
        .reset_index(name="rows")
        .sort_values("rows", ascending=False)
    )
    method_table["percentage"] = method_table["rows"] / total * 100
    method_table.to_csv(PROCESSED / "jewish_share_temporal_assignment_methods.csv", index=False)

    bucket_order = [
        "within +/-1 year",
        "within +/-5 years",
        "within +/-10 years",
        "within +/-20 years",
        "20+ years away",
        "missing",
    ]
    bucket_table = (
        df.groupby("temporal_distance_bucket")
        .size()
        .reindex(bucket_order, fill_value=0)
        .reset_index(name="rows")
        .rename(columns={"temporal_distance_bucket": "temporal_distance_bucket"})
    )
    bucket_table["percentage"] = bucket_table["rows"] / total * 100
    bucket_table.to_csv(PROCESSED / "jewish_share_temporal_distance_buckets.csv", index=False)

    major_rows = []
    for hebrew, english in MAJOR_ORIGINS.items():
        sub = df[df["origin_country"].eq(hebrew)].copy()
        if sub.empty:
            continue
        by_share = (
            sub.groupby(["jewish_share", "source_year_used", "assignment_method", "jewish_community_reconstruction_method"], dropna=False)
            .agg(
                rows=("immigrant_id", "size"),
                min_aliyah_year=("aliyah_year", "min"),
                max_aliyah_year=("aliyah_year", "max"),
                aliyah_year_count=("aliyah_year", "nunique"),
                min_source_year_gap=("source_year_gap", "min"),
                max_source_year_gap=("source_year_gap", "max"),
            )
            .reset_index()
            .sort_values("rows", ascending=False)
        )
        for _, row in by_share.iterrows():
            major_rows.append(
                {
                    "origin_country": english,
                    "origin_country_raw": hebrew,
                    **row.to_dict(),
                }
            )
    major = pd.DataFrame(major_rows)
    major.to_csv(PROCESSED / "jewish_share_major_origin_temporal_audit.csv", index=False)

    by_origin_year = (
        df.groupby(["origin_country", "origin_country_iso3", "aliyah_year", "assignment_method"], dropna=False)
        .agg(
            rows=("immigrant_id", "size"),
            jewish_share=("jewish_share", "median"),
            source_year_used=("source_year_used", "median"),
            source_year_gap=("source_year_gap", "median"),
        )
        .reset_index()
        .sort_values(["rows"], ascending=False)
    )
    by_origin_year.to_csv(PROCESSED / "jewish_share_origin_year_assignment_detail.csv", index=False)

    same_year = int(df["source_year_gap"].eq(0).sum())
    country_year = int(method_table.loc[method_table["assignment_method"].eq("country + aliyah year"), "rows"].sum())
    historical = int(method_table.loc[method_table["assignment_method"].str.contains("historical", na=False), "rows"].sum())
    snapshot = int(method_table.loc[method_table["assignment_method"].eq("2020 snapshot approximation"), "rows"].sum())
    modern_approx = int(method_table.loc[method_table["assignment_method"].eq("modern-country approximation"), "rows"].sum())
    missing = int(method_table.loc[method_table["assignment_method"].eq("missing"), "rows"].sum())

    classification = "C. Mostly modern-country proxy"
    if same_year / total > 0.8:
        classification = "A. True pre-Aliyah historical feature"
    elif (same_year + historical) / total > 0.8 and snapshot / total < 0.2:
        classification = "B. Mostly historical with limited approximations"
    elif snapshot / total > 0.2:
        classification = "C. Mostly modern-country proxy"
    if missing / total > 0.5:
        classification = "D. Not suitable as a pre-Aliyah feature"

    summary = f"""# Jewish Share Temporal Validation Audit

## Assignment Method Coverage

{markdown_table(method_table)}

## Temporal Distance From Aliyah Year

{markdown_table(bucket_table)}

## Major Origin Audit

{markdown_table(major)}

## Direct Answer

Did every immigrant receive a Jewish-share value corresponding to the Aliyah year?

**No.**

Rows with exact same-year source alignment: {same_year:,} ({same_year / total * 100:.2f}%).

The feature was largely constructed from a mix of:

- 1990 historical estimates for USSR and Soviet successor republics: {historical:,} rows ({historical / total * 100:.2f}%)
- 2020 country snapshot approximations for non-historical/direct modern countries: {snapshot:,} rows ({snapshot / total * 100:.2f}%)
- Rare modern-country successor approximations: {modern_approx:,} rows ({modern_approx / total * 100:.2f}%)
- Missing values: {missing:,} rows ({missing / total * 100:.2f}%)

## Classification

**{classification}.**

Reason: the feature is not a true country + Aliyah-year panel. It has strong source-backed historical coverage for USSR-style cohorts, but a large share of non-FSU rows use the 2020 AJYB/DellaPergola-derived country snapshot. Therefore it should not be interpreted as a precise pre-Aliyah historical Jewish-share feature for every immigrant.
"""
    (DOCS / "jewish_share_temporal_validation_audit.md").write_text(summary)

    print("Assignment methods")
    print(method_table.to_string(index=False))
    print("\nTemporal buckets")
    print(bucket_table.to_string(index=False))
    print("\nMajor origins")
    print(major.to_string(index=False))
    print("\nClassification:", classification)


def markdown_table(df: pd.DataFrame) -> str:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_float_dtype(out[col]):
            out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.6g}")
        elif pd.api.types.is_integer_dtype(out[col]):
            out[col] = out[col].map(lambda x: f"{x:,}")
    headers = list(out.columns)
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in out.iterrows():
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
