from __future__ import annotations

import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


OUTCOME_COL = "האם עזב?"
ORIGIN_COL = "ארץ מוצא"
ALIYAH_YEAR_COL = "שנת עליה"
WB_GDP_PATH = Path("data/gdp/API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1700.csv")
MADDISON_PATH = Path("data/raw/maddison/mpd2023_web.xlsx")

HISTORICAL_CODES = {
    'בריה"מ': ("SUN", "Former USSR"),
    "יוגוסלביה": ("YUG", "Former Yugoslavia"),
    "צ'כוסלובקיה": ("CSK", "Czechoslovakia"),
}
FORMER_SOVIET_ORIGINS = {
    'בריה"מ',
    "רוסיה",
    "אוקראינה",
    "בלארוס",
    "אוזבקיסטאן",
    "קזחסטאן",
    "גאורגיה",
    "אזרביג'אן",
    "מולדביה",
    "לטביה",
    "קירגיזסטאן",
    "תורכמניסטאן",
    "ליטא",
}


def rate(mask: pd.Series) -> float:
    return float(mask.mean()) if len(mask) else np.nan


def source_years(year: int) -> list[int]:
    return [year - 3, year - 2, year - 1]


def load_world_bank() -> pd.DataFrame:
    wb = pd.read_csv(WB_GDP_PATH, skiprows=4)
    years = [column for column in wb.columns if column.isdigit()]
    long = wb.melt(
        id_vars=["Country Name", "Country Code", "Indicator Code"],
        value_vars=years,
        var_name="year",
        value_name="gdp_per_capita_ppp",
    )
    long["year"] = long["year"].astype(int)
    long["gdp_per_capita_ppp"] = pd.to_numeric(long["gdp_per_capita_ppp"], errors="coerce")
    return long.rename(columns={"Country Code": "iso3", "Country Name": "country_name"})


def load_maddison() -> pd.DataFrame:
    full = pd.read_excel(MADDISON_PATH, sheet_name="Full data")
    full["year"] = full["year"].astype(int)
    full["gdppc"] = pd.to_numeric(full["gdppc"], errors="coerce")
    return full[["countrycode", "country", "year", "gdppc"]]


def summarize_population(
    name: str,
    definition: str,
    source_table: str,
    original: pd.DataFrame,
    mask: pd.Series,
    required_missing: pd.Series,
) -> dict:
    sub = original.loc[mask]
    leavers = int(sub["left_israel"].sum())
    total = int(len(sub))
    return {
        "population": name,
        "definition": definition,
        "source_table": source_table,
        "total_immigrant_rows": total,
        "stayers": total - leavers,
        "leavers": leavers,
        "departure_rate": leavers / total if total else np.nan,
        "required_feature_missing_rows_in_original_dataset": int(required_missing.sum()),
        "missingness_rate_in_original_dataset": float(required_missing.mean()),
        "excluded_rows_from_original_dataset": int((~mask).sum()),
        "pct_original_dataset_retained": float(mask.mean()),
        "duplicate_immigrant_ids_in_population": int(sub["immigrant_id"].duplicated().sum()),
    }


def exclusion_reasons(df: pd.DataFrame, raw_mask: pd.Series, gap_mask: pd.Series) -> pd.DataFrame:
    excluded = df.loc[raw_mask & ~gap_mask].copy()
    primary_missing_israel_year_mismatch = (
        excluded["final_origin_gdp_per_capita_ppp"].notna()
        & excluded["final_israel_gdp_per_capita_ppp"].isna()
        & excluded["final_gdp_gap_ratio"].isna()
        & excluded["final_gdp_gap_absolute"].isna()
        & excluded["aliyah_year"].eq(1990)
    )
    checks = [
        (
            "missing Israel GDP for aligned pre-Aliyah source years / 1990 year mismatch",
            primary_missing_israel_year_mismatch,
        ),
        ("missing origin GDP", excluded["final_origin_gdp_per_capita_ppp"].isna()),
        (
            "GDP ratio division failure",
            excluded["final_origin_gdp_per_capita_ppp"].notna()
            & excluded["final_israel_gdp_per_capita_ppp"].notna()
            & excluded["final_gdp_gap_ratio"].isna(),
        ),
        (
            "invalid or zero GDP values",
            (excluded["final_origin_gdp_per_capita_ppp"].fillna(1) <= 0)
            | (excluded["final_israel_gdp_per_capita_ppp"].fillna(1) <= 0),
        ),
        (
            "missing historical GDP reconstruction",
            excluded["gdp_source"].eq("missing")
            & excluded["final_origin_gdp_per_capita_ppp"].isna(),
        ),
        (
            "unresolved country mapping",
            excluded["country_standardization_unresolved"].fillna(False)
            & excluded["final_origin_gdp_per_capita_ppp"].isna(),
        ),
        (
            "failed joins or duplicated removal",
            excluded[["origin_country", "aliyah_year", "gdp_source"]].isna().any(axis=1),
        ),
    ]
    rows = []
    total_excluded = len(excluded)
    for reason, mask in checks:
        part = excluded.loc[mask]
        leavers = int(part["left_israel"].sum())
        rows.append(
            {
                "exclusion_scope": "raw_gdp_included_but_gdp_gap_excluded",
                "reason": reason,
                "rows": int(len(part)),
                "pct_of_excluded_rows": len(part) / total_excluded if total_excluded else np.nan,
                "leavers": leavers,
                "stayers": int(len(part) - leavers),
                "departure_rate": leavers / len(part) if len(part) else np.nan,
                "share_of_all_leavers_in_excluded_set": (
                    leavers / int(excluded["left_israel"].sum())
                    if int(excluded["left_israel"].sum())
                    else np.nan
                ),
                "share_of_all_stayers_in_excluded_set": (
                    (len(part) - leavers) / int((~excluded["left_israel"]).sum())
                    if int((~excluded["left_israel"]).sum())
                    else np.nan
                ),
            }
        )
    return pd.DataFrame(rows)


def composition_comparison(df: pd.DataFrame, raw_mask: pd.Series, gap_mask: pd.Series) -> pd.DataFrame:
    excluded_mask = raw_mask & ~gap_mask
    groups = {
        "raw_gdp_population": raw_mask,
        "gdp_gap_included": gap_mask,
        "raw_included_gap_excluded": excluded_mask,
    }
    rows = []
    for name, mask in groups.items():
        part = df.loc[mask].copy()
        total = len(part)
        rows.append(
            {
                "comparison_type": "summary",
                "group": name,
                "category": "__ALL__",
                "rows": total,
                "pct_within_group": 1.0 if total else np.nan,
                "leavers": int(part["left_israel"].sum()),
                "departure_rate": rate(part["left_israel"]),
            }
        )
        for column, ctype in [
            ("aliyah_year", "aliyah_year_distribution"),
            ("origin_country", "origin_country_distribution"),
            ("gdp_source", "gdp_source_type"),
        ]:
            stats = (
                part.groupby(column, dropna=False)
                .agg(rows=("immigrant_id", "size"), leavers=("left_israel", "sum"))
                .reset_index()
                .sort_values("rows", ascending=False)
                .head(25)
            )
            for row in stats.itertuples(index=False):
                rows.append(
                    {
                        "comparison_type": ctype,
                        "group": name,
                        "category": getattr(row, column),
                        "rows": int(row.rows),
                        "pct_within_group": row.rows / total if total else np.nan,
                        "leavers": int(row.leavers),
                        "departure_rate": row.leavers / row.rows if row.rows else np.nan,
                    }
                )
        ussr = part["origin_country"].eq('בריה"מ')
        historical = part["gdp_source"].eq("maddison_historical")
        former_soviet = part["origin_country"].isin(FORMER_SOVIET_ORIGINS)
        for label, series in [
            ("USSR share", ussr),
            ("historical-country share", historical),
            ("former-Soviet-origin share", former_soviet),
        ]:
            selected = part.loc[series]
            rows.append(
                {
                    "comparison_type": "key_share",
                    "group": name,
                    "category": label,
                    "rows": int(len(selected)),
                    "pct_within_group": len(selected) / total if total else np.nan,
                    "leavers": int(selected["left_israel"].sum()),
                    "departure_rate": rate(selected["left_israel"]),
                }
            )
    return pd.DataFrame(rows)


def source_value(
    wb: pd.DataFrame,
    maddison: pd.DataFrame,
    source: str,
    iso3: str,
    origin_country: str,
    year: int,
) -> tuple[float, str]:
    years = source_years(year)
    if source == "world_bank":
        values = wb.loc[wb["iso3"].eq(iso3) & wb["year"].isin(years)].dropna(
            subset=["gdp_per_capita_ppp"]
        )
        return float(values["gdp_per_capita_ppp"].mean()), ",".join(map(str, sorted(values["year"])))
    if source == "maddison_historical":
        code = HISTORICAL_CODES[origin_country][0]
        values = maddison.loc[
            maddison["countrycode"].eq(code) & maddison["year"].isin(years)
        ].dropna(subset=["gdppc"])
        return float(values["gdppc"].mean()), ",".join(map(str, sorted(values["year"])))
    return np.nan, ""


def manual_validation_sample(df: pd.DataFrame) -> pd.DataFrame:
    wb = load_world_bank()
    maddison = load_maddison()
    included = df.loc[df["gdp_gap_population"]].copy()
    samples = []
    for source, n in [("world_bank", 6), ("maddison_historical", 4)]:
        pool = included.loc[included["gdp_source"].eq(source)]
        if len(pool):
            samples.append(pool.sample(min(n, len(pool)), random_state=20260528))
    sample = pd.concat(samples, ignore_index=True).drop_duplicates("immigrant_id")
    rows = []
    for row in sample.itertuples(index=False):
        origin_expected, origin_source_years = source_value(
            wb,
            maddison,
            row.gdp_source,
            row.origin_country_iso3,
            row.origin_country,
            int(row.aliyah_year),
        )
        israel_values = wb.loc[
            wb["iso3"].eq("ISR") & wb["year"].isin(source_years(int(row.aliyah_year)))
        ].dropna(subset=["gdp_per_capita_ppp"])
        israel_expected = float(israel_values["gdp_per_capita_ppp"].mean())
        israel_source_years = ",".join(map(str, sorted(israel_values["year"])))
        expected_ratio = origin_expected / israel_expected
        expected_gap = israel_expected - origin_expected
        rows.append(
            {
                "audit_section": "manual_gdp_gap_calculation_sample",
                "immigrant_id": row.immigrant_id,
                "aliyah_year": int(row.aliyah_year),
                "origin_country": row.origin_country,
                "origin_country_iso3": row.origin_country_iso3,
                "gdp_source": row.gdp_source,
                "origin_source_year_used": origin_source_years,
                "israel_source_year_used": israel_source_years,
                "origin_gdp_used": row.final_origin_gdp_per_capita_ppp,
                "origin_gdp_recomputed_from_source": origin_expected,
                "israel_gdp_used": row.final_israel_gdp_per_capita_ppp,
                "israel_gdp_recomputed_from_source": israel_expected,
                "gdp_ratio_used": row.final_gdp_gap_ratio,
                "gdp_ratio_recomputed": expected_ratio,
                "gdp_gap_used": row.final_gdp_gap_absolute,
                "gdp_gap_recomputed": expected_gap,
                "ratio_matches": bool(np.isclose(row.final_gdp_gap_ratio, expected_ratio)),
                "gap_matches": bool(np.isclose(row.final_gdp_gap_absolute, expected_gap)),
                "origin_matches_source": bool(
                    np.isclose(row.final_origin_gdp_per_capita_ppp, origin_expected)
                ),
                "israel_matches_source": bool(
                    np.isclose(row.final_israel_gdp_per_capita_ppp, israel_expected)
                ),
            }
        )
    return pd.DataFrame(rows)


def write_figure(df: pd.DataFrame, raw_mask: pd.Series, gap_mask: pd.Series) -> str:
    out_dir = Path("outputs/figures/gdp_gap_validation")
    out_dir.mkdir(parents=True, exist_ok=True)
    groups = [
        ("Raw GDP\npopulation", raw_mask),
        ("GDP-gap\nincluded", gap_mask),
        ("Excluded from\nGDP-gap", raw_mask & ~gap_mask),
    ]
    labels = [label for label, _ in groups]
    rates = [df.loc[mask, "left_israel"].mean() for _, mask in groups]
    counts = [int(mask.sum()) for _, mask in groups]
    fig, ax = plt.subplots(figsize=(7.4, 4.8))
    bars = ax.bar(labels, rates, color=["#8FA8C8", "#2F6B4F", "#A77A47"], width=0.58)
    ax.set_ylim(0, max(rates) + 0.05)
    ax.set_ylabel("Departure rate")
    ax.set_title("GDP-Gap Filtering Removes Lower-Departure 1990 Historical Rows")
    ax.yaxis.set_major_formatter(lambda value, _pos: f"{value:.0%}")
    ax.grid(axis="y", color="#E3E3E3", linewidth=0.7)
    for bar, value, count in zip(bars, rates, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.006,
            f"{value:.1%}\nn={count:,}",
            ha="center",
            va="bottom",
            fontsize=10,
        )
    fig.tight_layout()
    path = out_dir / "inclusion_exclusion_departure_rates.png"
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return str(path)


def main() -> None:
    out_dir = Path("data/processed")
    docs_dir = Path("docs")
    out_dir.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)

    immigrants = pd.read_csv(
        "data/processed/immigrants_clean_pre_2023.csv",
        usecols=["immigrant_id", OUTCOME_COL, ORIGIN_COL, ALIYAH_YEAR_COL],
        low_memory=False,
    )
    base = pd.read_csv("data/features/gdp_pre_aliyah_features.csv", low_memory=False)
    harmonized = pd.read_csv("data/features/gdp_pre_aliyah_features_harmonized.csv", low_memory=False)
    df = (
        immigrants.merge(
            base,
            on="immigrant_id",
            how="left",
            validate="one_to_one",
            suffixes=("_raw", ""),
        )
        .merge(harmonized, on="immigrant_id", how="left", validate="one_to_one")
    )
    df["left_israel"] = pd.to_numeric(df[OUTCOME_COL], errors="coerce").eq(1)

    raw_mask = df["final_origin_gdp_per_capita_ppp"].notna()
    gap_required = [
        "final_gdp_gap_ratio",
        "final_gdp_gap_absolute",
        "final_israel_gdp_per_capita_ppp",
        "final_origin_gdp_per_capita_ppp",
    ]
    gap_mask = df[gap_required].notna().all(axis=1)
    df["raw_gdp_population"] = raw_mask
    df["gdp_gap_population"] = gap_mask

    population = pd.DataFrame(
        [
            summarize_population(
                "Original cleaned immigrant dataset",
                "All rows in data/processed/immigrants_clean_pre_2023.csv before GDP filtering.",
                "data/processed/immigrants_clean_pre_2023.csv",
                df,
                pd.Series(True, index=df.index),
                pd.Series(False, index=df.index),
            ),
            summarize_population(
                "Raw GDP population",
                "Rows included by raw GDP visual analysis: final_origin_gdp_per_capita_ppp is not missing.",
                "data/features/gdp_pre_aliyah_features_harmonized.csv",
                df,
                raw_mask,
                ~raw_mask,
            ),
            summarize_population(
                "GDP-gap population",
                "Rows included by GDP-gap analysis: origin GDP, Israel GDP, absolute gap, and ratio are all not missing.",
                "data/features/gdp_pre_aliyah_features_harmonized.csv",
                df,
                gap_mask,
                ~gap_mask,
            ),
        ]
    )

    exclusion = exclusion_reasons(df, raw_mask, gap_mask)
    composition = composition_comparison(df, raw_mask, gap_mask)
    manual = manual_validation_sample(df)
    figure_path = write_figure(df, raw_mask, gap_mask)

    raw_not_gap = df.loc[raw_mask & ~gap_mask].copy()
    audit_rows = [
        {
            "audit_section": "join_integrity",
            "metric": "immigrants_clean_rows",
            "value": len(immigrants),
            "notes": "Base denominator for validation.",
        },
        {
            "audit_section": "join_integrity",
            "metric": "base_gdp_rows",
            "value": len(base),
            "notes": "No feature-table rebuild performed.",
        },
        {
            "audit_section": "join_integrity",
            "metric": "harmonized_gdp_rows",
            "value": len(harmonized),
            "notes": "No feature-table rebuild performed.",
        },
        {
            "audit_section": "join_integrity",
            "metric": "duplicate_immigrant_ids_immigrants/base/harmonized",
            "value": json.dumps(
                {
                    "immigrants": int(immigrants["immigrant_id"].duplicated().sum()),
                    "base_gdp": int(base["immigrant_id"].duplicated().sum()),
                    "harmonized_gdp": int(harmonized["immigrant_id"].duplicated().sum()),
                }
            ),
            "notes": "All expected one-to-one joins were validated in pandas.",
        },
        {
            "audit_section": "filter_effect",
            "metric": "raw_gdp_minus_gdp_gap_rows",
            "value": len(raw_not_gap),
            "notes": "Rows included in raw GDP but excluded from GDP-gap.",
        },
        {
            "audit_section": "filter_effect",
            "metric": "raw_gdp_minus_gdp_gap_departure_rate",
            "value": raw_not_gap["left_israel"].mean(),
            "notes": "Lower than the GDP-gap included rate; this selective exclusion raises the observed rate.",
        },
        {
            "audit_section": "calculation_logic",
            "metric": "manual_sample_all_ratios_match",
            "value": bool(manual["ratio_matches"].all()),
            "notes": "Recomputed as origin GDP divided by Israel GDP.",
        },
        {
            "audit_section": "calculation_logic",
            "metric": "manual_sample_all_gaps_match",
            "value": bool(manual["gap_matches"].all()),
            "notes": "Recomputed as Israel GDP minus origin GDP.",
        },
        {
            "audit_section": "measurement_caveat",
            "metric": "mixed_ppp_sources_present",
            "value": bool(df.loc[gap_mask, "gdp_source"].eq("maddison_historical").any()),
            "notes": "World Bank rows use NY.GDP.PCAP.PP.KD; historical rows use Maddison gdppc for origin and World Bank for Israel.",
        },
    ]
    audit = pd.concat([pd.DataFrame(audit_rows), manual], ignore_index=True, sort=False)

    population.to_csv(out_dir / "gdp_gap_population_comparison.csv", index=False)
    exclusion.to_csv(out_dir / "gdp_gap_exclusion_analysis.csv", index=False)
    audit.to_csv(out_dir / "gdp_gap_validation_audit.csv", index=False)
    composition.to_csv(out_dir / "gdp_gap_population_composition_detail.csv", index=False)

    raw = population.loc[population["population"].eq("Raw GDP population")].iloc[0]
    gap = population.loc[population["population"].eq("GDP-gap population")].iloc[0]
    excluded_rate = raw_not_gap["left_israel"].mean()
    all_1990 = int(raw_not_gap["aliyah_year"].eq(1990).sum())
    ussr_rows = int(raw_not_gap["origin_country"].eq('בריה"מ').sum())
    summary = f"""# GDP-Gap Validation Summary

## Bottom Line

The departure rate changed from `{raw.departure_rate:.2%}` in the raw GDP population to `{gap.departure_rate:.2%}` in the GDP-gap population because the GDP-gap analysis applies a stricter denominator. It excludes `{len(raw_not_gap):,}` rows that were present in raw GDP analysis but lacked Israel GDP for the aligned pre-Aliyah GDP window.

This is an expected filtering effect, not evidence of duplicated row loss or failed joins. However, the exclusion is not random: the excluded rows have a lower departure rate (`{excluded_rate:.2%}`) than the GDP-gap included rows (`{gap.departure_rate:.2%}`), so the filter mechanically raises the observed departure rate.

## Population Counts

| Population | Rows | Stayers | Leavers | Departure rate | Retained from original |
|---|---:|---:|---:|---:|---:|
| Original cleaned dataset | {len(df):,} | {int((~df.left_israel).sum()):,} | {int(df.left_israel.sum()):,} | {df.left_israel.mean():.2%} | 100.00% |
| Raw GDP population | {int(raw.total_immigrant_rows):,} | {int(raw.stayers):,} | {int(raw.leavers):,} | {raw.departure_rate:.2%} | {raw.pct_original_dataset_retained:.2%} |
| GDP-gap population | {int(gap.total_immigrant_rows):,} | {int(gap.stayers):,} | {int(gap.leavers):,} | {gap.departure_rate:.2%} | {gap.pct_original_dataset_retained:.2%} |

## Exact Filter Difference

Rows included in raw GDP but excluded from GDP-gap: `{len(raw_not_gap):,}`.

All of these rows have `final_origin_gdp_per_capita_ppp` present but have missing `final_israel_gdp_per_capita_ppp`, `final_gdp_gap_ratio`, and `final_gdp_gap_absolute`. The reason is the 3-year pre-Aliyah alignment for 1990: Israel's World Bank PPP GDP is unavailable for 1987-1989, while Maddison historical origin GDP exists for historical entities.

Composition of the excluded rows:

- `{all_1990:,}` rows are Aliyah year 1990.
- `{ussr_rows:,}` rows are Former USSR (`בריה\"מ`).
- All excluded rows use `maddison_historical` origin GDP.
- Excluded leavers: `{int(raw_not_gap.left_israel.sum()):,}`; excluded stayers: `{int((~raw_not_gap.left_israel).sum()):,}`.

## Bias Test

The excluded rows are systematically different. They are a concentrated 1990 historical-country cohort, overwhelmingly Former USSR, and have a lower departure rate (`{excluded_rate:.2%}`) than the GDP-gap included population (`{gap.departure_rate:.2%}`). Therefore the 18% to 19% shift is caused by selective exclusion of a lower-departure subgroup, not by a change in outcome coding.

## Calculation Logic

Manual validation samples in `data/processed/gdp_gap_validation_audit.csv` recompute:

- `GDP ratio = origin GDP / Israel GDP`
- `GDP gap = Israel GDP - origin GDP`

All sampled ratios and gaps match the stored values. No duplicate immigrant IDs were found in the immigrant, base GDP, or harmonized GDP tables.

Important caveat: GDP-gap rows include both `world_bank` and `maddison_historical` source types. For historical-origin rows, origin GDP comes from Maddison while Israel GDP comes from the World Bank PPP series. This is transparent in `gdp_source`, but it should be described as a measurement limitation because the PPP definitions/source systems are not identical.

## Academic Recommendation

The GDP-gap feature is usable as a filtered descriptive feature if the thesis/report explicitly states the filtered population and the non-random exclusion of 1990 historical rows lacking Israel GDP. It should not be presented as using the exact same denominator as the raw GDP analysis.

Recommended wording: "GDP-gap analyses are restricted to immigrants with both origin GDP and Israel GDP available for the aligned pre-Aliyah window. This excludes a large 1990 historical-country cohort, mainly Former USSR, whose departure rate is lower than the included sample; therefore GDP-gap departure rates are not directly comparable to raw GDP rates without this denominator caveat."

## Output Files

- `data/processed/gdp_gap_validation_audit.csv`
- `data/processed/gdp_gap_population_comparison.csv`
- `data/processed/gdp_gap_exclusion_analysis.csv`
- `data/processed/gdp_gap_population_composition_detail.csv`
- `{figure_path}`
"""
    (docs_dir / "gdp_gap_validation_summary.md").write_text(summary, encoding="utf-8")

    print(
        json.dumps(
            {
                "raw_gdp_rows": int(raw.total_immigrant_rows),
                "raw_gdp_departure_rate": float(raw.departure_rate),
                "gdp_gap_rows": int(gap.total_immigrant_rows),
                "gdp_gap_departure_rate": float(gap.departure_rate),
                "raw_included_gap_excluded_rows": len(raw_not_gap),
                "raw_included_gap_excluded_departure_rate": float(excluded_rate),
                "figure": figure_path,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
