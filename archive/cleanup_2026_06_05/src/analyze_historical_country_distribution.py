from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def compact_json(records: object) -> str:
    return json.dumps(records, ensure_ascii=False, separators=(",", ":"))


def concentration_note(year_counts: pd.Series) -> str:
    total = int(year_counts.sum())
    if not total:
        return "no rows"
    top_year = int(year_counts.idxmax())
    top_share = float(year_counts.max() / total)
    rolling = year_counts.sort_index().rolling(window=3, min_periods=1).sum()
    peak_end = int(rolling.idxmax())
    peak_start = max(int(year_counts.index.min()), peak_end - 2)
    peak_share = float(rolling.max() / total)
    if peak_share >= 0.75:
        return f"highly concentrated in {peak_start}-{peak_end}"
    if peak_share >= 0.50:
        return f"moderately concentrated in {peak_start}-{peak_end}"
    return f"dispersed; peak year {top_year} has {top_share:.1%}"


def analyze(
    immigrants_path: Path,
    crosswalk_path: Path,
    output_path: Path,
) -> pd.DataFrame:
    immigrants = pd.read_csv(
        immigrants_path,
        usecols=["ארץ מוצא", "שנת עליה"],
        low_memory=False,
    ).rename(columns={"ארץ מוצא": "origin_country_raw", "שנת עליה": "aliyah_year"})
    crosswalk = pd.read_csv(crosswalk_path, keep_default_na=False)
    historical = crosswalk.loc[
        crosswalk["review_category"].eq("historical_country")
        & crosswalk["manual_review_required"].astype(bool),
        ["origin_country_raw", "mapping_status", "recommended_action", "notes"],
    ]

    total_rows = len(immigrants)
    rows = []
    for item in historical.itertuples(index=False):
        subset = immigrants.loc[immigrants["origin_country_raw"].eq(item.origin_country_raw)]
        year_counts = subset["aliyah_year"].value_counts().sort_index()
        if year_counts.empty:
            continue
        total = int(year_counts.sum())
        first_year = int(year_counts.index.min())
        last_year = int(year_counts.index.max())
        decade_counts = (
            ((subset["aliyah_year"] // 10) * 10)
            .value_counts()
            .sort_index()
            .rename_axis("decade")
            .reset_index(name="rows")
        )
        top_years = (
            year_counts.sort_values(ascending=False)
            .head(5)
            .rename_axis("aliyah_year")
            .reset_index(name="rows")
            .to_dict("records")
        )
        rolling = year_counts.rolling(window=3, min_periods=1).sum()
        peak_end = int(rolling.idxmax())
        peak_start = max(first_year, peak_end - 2)
        peak_rows = int(rolling.max())
        peak_share = peak_rows / total
        for aliyah_year, count in year_counts.items():
            rows.append(
                {
                    "origin_country_raw": item.origin_country_raw,
                    "review_category": "historical_country",
                    "mapping_status": item.mapping_status,
                    "recommended_action": item.recommended_action,
                    "total_immigrant_rows": total,
                    "pct_full_dataset": total / total_rows * 100,
                    "first_aliyah_year_observed": first_year,
                    "last_aliyah_year_observed": last_year,
                    "aliyah_year": int(aliyah_year),
                    "aliyah_year_rows": int(count),
                    "aliyah_year_pct_within_entity": int(count) / total * 100,
                    "peak_3yr_window": f"{peak_start}-{peak_end}",
                    "peak_3yr_window_rows": peak_rows,
                    "peak_3yr_window_pct_within_entity": peak_share * 100,
                    "top_5_aliyah_years_json": compact_json(top_years),
                    "decade_distribution_json": compact_json(decade_counts.to_dict("records")),
                    "wave_concentration_assessment": concentration_note(year_counts),
                    "notes": item.notes,
                }
            )
    output = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False)
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--immigrants", default="data/processed/immigrants_clean_pre_2023.csv")
    parser.add_argument("--crosswalk", default="data/mappings/origin_country_to_iso3.csv")
    parser.add_argument(
        "--output", default="data/processed/historical_country_distribution_analysis.csv"
    )
    args = parser.parse_args()
    output = analyze(Path(args.immigrants), Path(args.crosswalk), Path(args.output))
    summary = (
        output.drop_duplicates("origin_country_raw")[
            [
                "origin_country_raw",
                "total_immigrant_rows",
                "pct_full_dataset",
                "first_aliyah_year_observed",
                "last_aliyah_year_observed",
                "peak_3yr_window",
                "peak_3yr_window_pct_within_entity",
            ]
        ]
        .sort_values("total_immigrant_rows", ascending=False)
    )
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
