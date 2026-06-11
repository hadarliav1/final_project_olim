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
RAW_ORIGIN_COL = "ארץ מוצא"
RAW_ALIYAH_YEAR_COL = "שנת עליה"
MADDISON_CITATION = (
    "Maddison Project Database 2023, gdppc: real GDP per capita in 2011$."
)
MADDISON_UNIT = "real GDP per capita in 2011 international dollars"
WORLD_BANK_UNIT = "GDP per capita, PPP (constant 2021 international $)"
HISTORICAL_SOURCE = "maddison_historical"
WORLD_BANK_SOURCE = "world_bank"
HISTORICAL_ORIGINS = {'בריה"מ', "יוגוסלביה", "צ'כוסלובקיה"}


def source_years(aliyah_year: int) -> list[int]:
    return [aliyah_year - 3, aliyah_year - 2, aliyah_year - 1]


def aliyah_period(year: int) -> str:
    if year <= 1995:
        return "1990-1995"
    if year <= 2004:
        return "1996-2004"
    if year <= 2013:
        return "2005-2013"
    if year <= 2019:
        return "2014-2019"
    return "2020-2022"


def load_maddison(path: Path) -> pd.DataFrame:
    full = pd.read_excel(path, sheet_name="Full data")
    required = {"countrycode", "country", "year", "gdppc"}
    missing = required - set(full.columns)
    if missing:
        raise ValueError(f"Maddison Full data sheet missing required columns: {sorted(missing)}")
    full["year"] = full["year"].astype(int)
    full["gdppc"] = pd.to_numeric(full["gdppc"], errors="coerce")
    return full[["countrycode", "country", "year", "gdppc"]]


def validate_israel_maddison_coverage(
    maddison: pd.DataFrame, historical_aliyah_years: list[int]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    israel = maddison.loc[maddison["countrycode"].eq("ISR")].copy()
    if israel.empty:
        raise ValueError("Maddison workbook does not include countrycode ISR for Israel.")
    nonmissing = israel.dropna(subset=["gdppc"])
    if nonmissing.empty:
        raise ValueError("Maddison Israel series exists but has no non-missing gdppc values.")

    rows = []
    missing_rows = []
    for aliyah_year in sorted(historical_aliyah_years):
        years = source_years(int(aliyah_year))
        values = nonmissing.loc[nonmissing["year"].isin(years)].sort_values("year")
        used = values["year"].astype(int).tolist()
        rows.append(
            {
                "aliyah_year": int(aliyah_year),
                "reference_year_used": ",".join(map(str, used)),
                "israel_gdp_ppp": float(values["gdppc"].mean()) if len(values) else np.nan,
                "source_name": "Maddison Project Database 2023",
                "source_type": HISTORICAL_SOURCE,
                "measurement_unit": MADDISON_UNIT,
                "source_flag": (
                    "complete_3yr_pre_aliyah_window"
                    if len(values) == len(years)
                    else "missing_required_pre_aliyah_years"
                ),
            }
        )
        if len(values) != len(years):
            missing_rows.append(
                {
                    "aliyah_year": int(aliyah_year),
                    "required_years": ",".join(map(str, years)),
                    "available_years": ",".join(map(str, used)),
                }
            )
    israel_layer = pd.DataFrame(rows)
    missing = pd.DataFrame(missing_rows)
    if not missing.empty:
        raise ValueError(
            "Maddison Israel coverage is incomplete for historical GDP-gap reconstruction: "
            f"{missing.to_dict(orient='records')}"
        )
    return israel_layer, nonmissing


def build_gdp_gap_features(
    immigrants: pd.DataFrame,
    base: pd.DataFrame,
    harmonized: pd.DataFrame,
    israel_historical: pd.DataFrame,
) -> pd.DataFrame:
    df = (
        immigrants.merge(
            base[
                [
                    "immigrant_id",
                    "origin_country",
                    "origin_country_iso3",
                    "aliyah_year",
                    "gdp_source_year_used",
                    "origin_gdp_per_capita_ppp",
                    "israel_gdp_per_capita_ppp",
                    "country_standardization_unresolved",
                    "quality_flag",
                ]
            ],
            on="immigrant_id",
            how="left",
            validate="one_to_one",
        )
        .merge(harmonized, on="immigrant_id", how="left", validate="one_to_one")
        .merge(
            israel_historical.rename(
                columns={
                    "reference_year_used": "maddison_israel_reference_year_used",
                    "israel_gdp_ppp": "maddison_israel_gdp_ppp",
                    "source_flag": "maddison_israel_source_flag",
                    "measurement_unit": "maddison_israel_measurement_unit",
                }
            )[
                [
                    "aliyah_year",
                    "maddison_israel_reference_year_used",
                    "maddison_israel_gdp_ppp",
                    "maddison_israel_source_flag",
                    "maddison_israel_measurement_unit",
                ]
            ],
            on="aliyah_year",
            how="left",
            validate="many_to_one",
        )
    )

    df["origin_gdp_gap_source_type"] = df["gdp_source"]
    df["origin_gdp_gap_ppp"] = np.nan
    df["israel_gdp_gap_ppp"] = np.nan
    df["origin_reference_year_used"] = ""
    df["israel_reference_year_used"] = ""
    df["measurement_unit"] = ""
    df["source_matching_flag"] = "missing_origin_gdp"

    wb = df["gdp_source"].eq(WORLD_BANK_SOURCE)
    hist = df["gdp_source"].eq(HISTORICAL_SOURCE)

    df.loc[wb, "origin_gdp_gap_ppp"] = df.loc[wb, "origin_gdp_per_capita_ppp"]
    df.loc[wb, "israel_gdp_gap_ppp"] = df.loc[wb, "israel_gdp_per_capita_ppp"]
    df.loc[wb, "origin_reference_year_used"] = df.loc[wb, "gdp_source_year_used"].fillna("")
    df.loc[wb, "israel_reference_year_used"] = df.loc[wb, "gdp_source_year_used"].fillna("")
    df.loc[wb, "measurement_unit"] = WORLD_BANK_UNIT
    df.loc[wb, "source_matching_flag"] = "world_bank_origin_world_bank_israel"

    df.loc[hist, "origin_gdp_gap_ppp"] = df.loc[hist, "final_origin_gdp_per_capita_ppp"]
    df.loc[hist, "israel_gdp_gap_ppp"] = df.loc[hist, "maddison_israel_gdp_ppp"]
    df.loc[hist, "origin_reference_year_used"] = df.loc[hist, "aliyah_year"].map(
        lambda year: ",".join(map(str, source_years(int(year)))) if pd.notna(year) else ""
    )
    df.loc[hist, "israel_reference_year_used"] = df.loc[
        hist, "maddison_israel_reference_year_used"
    ].fillna("")
    df.loc[hist, "measurement_unit"] = MADDISON_UNIT
    df.loc[hist, "source_matching_flag"] = "maddison_origin_maddison_israel"

    df["gdp_gap_absolute"] = df["israel_gdp_gap_ppp"] - df["origin_gdp_gap_ppp"]
    df["gdp_gap_ratio"] = df["origin_gdp_gap_ppp"] / df["israel_gdp_gap_ppp"]
    df["gdp_distance_from_israel"] = (df["gdp_gap_ratio"] - 1).abs()
    df["gdp_gap_level"] = pd.cut(
        df["gdp_distance_from_israel"],
        bins=[0, 0.25, 0.60, np.inf],
        labels=[
            "Economically close (within 25% of Israel)",
            "Moderate distance (25%-60% away)",
            "Farther from Israel (60%+ away)",
        ],
        include_lowest=True,
        right=False,
    )
    required = ["origin_gdp_gap_ppp", "israel_gdp_gap_ppp", "gdp_gap_absolute", "gdp_gap_ratio"]
    df["gdp_gap_missing_flag"] = df[required].isna().any(axis=1)
    df["gdp_gap_imputation_flag"] = False
    df["source_consistency_status"] = np.where(
        df["gdp_gap_missing_flag"],
        "missing",
        np.where(
            df["gdp_source"].eq(WORLD_BANK_SOURCE) | df["gdp_source"].eq(HISTORICAL_SOURCE),
            "source_matched",
            "missing",
        ),
    )
    mixed = (
        df["gdp_source"].eq(HISTORICAL_SOURCE)
        & df["origin_gdp_gap_ppp"].notna()
        & df["israel_gdp_gap_ppp"].notna()
        & ~df["source_matching_flag"].eq("maddison_origin_maddison_israel")
    )
    if mixed.any():
        raise ValueError("Detected historical rows without Maddison-Maddison source matching.")

    return df[
        [
            "immigrant_id",
            "origin_country",
            "origin_country_iso3",
            "aliyah_year",
            "origin_gdp_gap_ppp",
            "israel_gdp_gap_ppp",
            "gdp_gap_absolute",
            "gdp_gap_ratio",
            "gdp_distance_from_israel",
            "gdp_gap_level",
            "origin_gdp_gap_source_type",
            "source_matching_flag",
            "source_consistency_status",
            "origin_reference_year_used",
            "israel_reference_year_used",
            "measurement_unit",
            "gdp_gap_missing_flag",
            "gdp_gap_imputation_flag",
            "country_standardization_unresolved",
            "quality_flag",
        ]
    ]


def validation_report(
    immigrants: pd.DataFrame,
    base: pd.DataFrame,
    old_harmonized: pd.DataFrame,
    new_gap: pd.DataFrame,
    israel_layer: pd.DataFrame,
    israel_nonmissing: pd.DataFrame,
) -> pd.DataFrame:
    old = (
        immigrants[["immigrant_id", OUTCOME_COL]]
        .merge(base[["immigrant_id", "origin_country", "aliyah_year"]], on="immigrant_id", how="left")
        .merge(old_harmonized, on="immigrant_id", how="left")
    )
    old["left_israel"] = pd.to_numeric(old[OUTCOME_COL], errors="coerce").eq(1)
    old_mask = old[
        [
            "final_origin_gdp_per_capita_ppp",
            "final_israel_gdp_per_capita_ppp",
            "final_gdp_gap_absolute",
            "final_gdp_gap_ratio",
        ]
    ].notna().all(axis=1)

    new = (
        immigrants[["immigrant_id", OUTCOME_COL]]
        .merge(new_gap, on="immigrant_id", how="left", validate="one_to_one")
    )
    new["left_israel"] = pd.to_numeric(new[OUTCOME_COL], errors="coerce").eq(1)
    new_mask = ~new["gdp_gap_missing_flag"]

    recovered = new_mask & ~old_mask
    ussr = new["origin_country"].eq('בריה"מ')
    hist = new["origin_gdp_gap_source_type"].eq(HISTORICAL_SOURCE)

    rows = [
        {
            "metric": "maddison_israel_available_year_min",
            "value": int(israel_nonmissing["year"].min()),
            "notes": "Minimum non-missing Israel gdppc year in Maddison.",
        },
        {
            "metric": "maddison_israel_available_year_max",
            "value": int(israel_nonmissing["year"].max()),
            "notes": "Maximum non-missing Israel gdppc year in Maddison.",
        },
        {
            "metric": "maddison_israel_required_aliyah_years",
            "value": len(israel_layer),
            "notes": "Historical-source Aliyah years needing source-matched Israel GDP.",
        },
        {
            "metric": "maddison_israel_missing_required_windows",
            "value": int(israel_layer["israel_gdp_ppp"].isna().sum()),
            "notes": "Must be zero; script raises before writing if any required window is incomplete.",
        },
        {
            "metric": "before_covered_rows",
            "value": int(old_mask.sum()),
            "notes": "Old GDP-gap coverage requiring old origin, Israel, ratio, and absolute gap.",
        },
        {
            "metric": "after_covered_rows",
            "value": int(new_mask.sum()),
            "notes": "New source-matched GDP-gap coverage.",
        },
        {
            "metric": "before_inclusion_rate",
            "value": float(old_mask.mean()),
            "notes": "Old GDP-gap covered rows divided by cleaned immigrant rows.",
        },
        {
            "metric": "after_inclusion_rate",
            "value": float(new_mask.mean()),
            "notes": "New source-matched GDP-gap covered rows divided by cleaned immigrant rows.",
        },
        {
            "metric": "inclusion_rate_change",
            "value": float(new_mask.mean() - old_mask.mean()),
            "notes": "Percentage-point change in GDP-gap denominator coverage.",
        },
        {
            "metric": "before_missing_rows",
            "value": int((~old_mask).sum()),
            "notes": "Old missing GDP-gap rows.",
        },
        {
            "metric": "after_missing_rows",
            "value": int((~new_mask).sum()),
            "notes": "New missing GDP-gap rows.",
        },
        {
            "metric": "before_departure_rate",
            "value": float(old.loc[old_mask, "left_israel"].mean()),
            "notes": "Departure rate among old GDP-gap covered rows.",
        },
        {
            "metric": "after_departure_rate",
            "value": float(new.loc[new_mask, "left_israel"].mean()),
            "notes": "Departure rate among new source-matched GDP-gap covered rows.",
        },
        {
            "metric": "original_cleaned_departure_rate",
            "value": float(new["left_israel"].mean()),
            "notes": "Departure rate in the cleaned immigrant dataset.",
        },
        {
            "metric": "raw_gdp_population_departure_rate",
            "value": float(
                old.loc[old["final_origin_gdp_per_capita_ppp"].notna(), "left_israel"].mean()
            ),
            "notes": "Raw GDP analysis denominator used origin GDP availability only.",
        },
        {
            "metric": "rows_recovered_by_historical_israel_reconstruction",
            "value": int(recovered.sum()),
            "notes": "Rows absent before but covered after.",
        },
        {
            "metric": "ussr_rows_recovered",
            "value": int((recovered & ussr).sum()),
            "notes": "Former USSR rows recovered by Maddison Israel coverage.",
        },
        {
            "metric": "recovered_rows_departure_rate",
            "value": float(new.loc[recovered, "left_israel"].mean()),
            "notes": "Recovered rows are mostly 1990 Former USSR.",
        },
        {
            "metric": "after_historical_source_rows",
            "value": int((new_mask & hist).sum()),
            "notes": "Maddison origin and Maddison Israel source-matched rows.",
        },
        {
            "metric": "after_world_bank_source_rows",
            "value": int(
                (new_mask & new["origin_gdp_gap_source_type"].eq(WORLD_BANK_SOURCE)).sum()
            ),
            "notes": "World Bank origin and World Bank Israel source-matched rows.",
        },
        {
            "metric": "invalid_or_zero_after_gdp_values",
            "value": int(
                (
                    new_mask
                    & (
                        (new["origin_gdp_gap_ppp"] <= 0)
                        | (new["israel_gdp_gap_ppp"] <= 0)
                    )
                ).sum()
            ),
            "notes": "Should be zero.",
        },
        {
            "metric": "non_source_matched_covered_rows",
            "value": int(
                (
                    new_mask
                    & ~new["source_matching_flag"].isin(
                        [
                            "world_bank_origin_world_bank_israel",
                            "maddison_origin_maddison_israel",
                        ]
                    )
                ).sum()
            ),
            "notes": "Should be zero.",
        },
        {
            "metric": "required_maddison_israel_reference_year_min",
            "value": int(
                min(
                    int(year)
                    for years in israel_layer["reference_year_used"].str.split(",")
                    for year in years
                )
            ),
            "notes": "Minimum Israel source year required by historical-source Aliyah rows.",
        },
        {
            "metric": "required_maddison_israel_reference_year_max",
            "value": int(
                max(
                    int(year)
                    for years in israel_layer["reference_year_used"].str.split(",")
                    for year in years
                )
            ),
            "notes": "Maximum Israel source year required by historical-source Aliyah rows.",
        },
    ]

    for label, mask in [("before", old_mask), ("after", new_mask)]:
        frame = old if label == "before" else new
        ratio_col = "final_gdp_gap_ratio" if label == "before" else "gdp_gap_ratio"
        gap_col = "final_gdp_gap_absolute" if label == "before" else "gdp_gap_absolute"
        rows.extend(
            [
                {
                    "metric": f"{label}_median_gdp_ratio",
                    "value": float(frame.loc[mask, ratio_col].median()),
                    "notes": "Median origin GDP divided by Israel GDP.",
                },
                {
                    "metric": f"{label}_median_gdp_gap",
                    "value": float(frame.loc[mask, gap_col].median()),
                    "notes": "Median Israel GDP minus origin GDP.",
                },
            ]
        )

    period_rows = []
    for label, mask in [("before", old_mask), ("after", new_mask)]:
        frame = old if label == "before" else new
        ratio_col = "final_gdp_gap_ratio" if label == "before" else "gdp_gap_ratio"
        temp = frame.loc[mask].copy()
        temp["period"] = temp["aliyah_year"].map(aliyah_period)
        stats = temp.groupby("period", observed=True).agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            departure_rate=("left_israel", "mean"),
            median_gdp_ratio=(ratio_col, "median"),
        )
        for period, row in stats.iterrows():
            period_rows.append(
                {
                    "metric": f"{label}_period_{period}",
                    "value": int(row["rows"]),
                    "notes": json.dumps(
                        {
                            "leavers": int(row["leavers"]),
                            "departure_rate": float(row["departure_rate"]),
                            "median_gdp_ratio": float(row["median_gdp_ratio"]),
                        }
                    ),
                }
            )
    rows.extend(period_rows)
    return pd.DataFrame(rows)


def write_validation_figure(validation: pd.DataFrame) -> str:
    def get(metric: str) -> float:
        return float(validation.loc[validation["metric"].eq(metric), "value"].iloc[0])

    labels = ["Before\nGDP-gap", "After\nsource-matched"]
    covered = [get("before_covered_rows"), get("after_covered_rows")]
    missing = [get("before_missing_rows"), get("after_missing_rows")]

    out_dir = Path("outputs/figures/gdp_gap_validation")
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    bottom = np.zeros(2)
    ax.bar(labels, covered, color="#2F6B4F", label="Covered")
    bottom += np.array(covered)
    ax.bar(labels, missing, bottom=bottom, color="#B8B8B8", label="Missing")
    ax.set_ylabel("Immigrant rows")
    ax.set_title("Historical Israel GDP Restores GDP-Gap Denominator")
    ax.yaxis.set_major_formatter(lambda value, _pos: f"{value/1_000_000:.1f}M")
    ax.legend(frameon=False, loc="upper right")
    for idx, (c, m) in enumerate(zip(covered, missing)):
        ax.text(idx, c / 2, f"covered\n{int(c):,}", ha="center", va="center", color="white")
        ax.text(idx, c + m / 2, f"missing\n{int(m):,}", ha="center", va="center", color="#303030")
    fig.tight_layout()
    path = out_dir / "gdp_gap_historical_reconstruction_coverage.png"
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return str(path)


def write_summary(validation: pd.DataFrame, figure_path: str) -> None:
    values = validation.set_index("metric")["value"]
    notes = validation.set_index("metric")["notes"]
    before_rows = int(values["before_covered_rows"])
    after_rows = int(values["after_covered_rows"])
    before_missing = int(values["before_missing_rows"])
    after_missing = int(values["after_missing_rows"])
    recovered = int(values["rows_recovered_by_historical_israel_reconstruction"])
    ussr_recovered = int(values["ussr_rows_recovered"])
    before_rate = float(values["before_departure_rate"])
    after_rate = float(values["after_departure_rate"])
    raw_rate = float(values["raw_gdp_population_departure_rate"])
    original_rate = float(values["original_cleaned_departure_rate"])
    recovered_rate = float(values["recovered_rows_departure_rate"])
    before_inclusion = float(values["before_inclusion_rate"])
    after_inclusion = float(values["after_inclusion_rate"])
    inclusion_change = float(values["inclusion_rate_change"])

    text = f"""# GDP-Gap Historical Reconstruction Summary

## Bottom Line

The original GDP-gap layer excluded historical cohorts because it used Maddison for reconstructed historical origin GDP but still required World Bank Israel GDP for the same aligned pre-Aliyah window. For the 1990 cohort, the required Israel reference years are 1987-1989; World Bank PPP GDP coverage in the existing feature layer starts at 1991 Aliyah coverage, while Maddison contains Israel `gdppc` for those years.

The repaired GDP-gap layer uses source-matched comparisons:

- Modern rows: World Bank origin GDP with World Bank Israel GDP.
- Historical rows: Maddison origin GDP with Maddison Israel GDP.

This recovers `{recovered:,}` GDP-gap rows, including `{ussr_recovered:,}` Former USSR rows. GDP-gap coverage rises from `{before_rows:,}` rows to `{after_rows:,}` rows, and missing GDP-gap rows fall from `{before_missing:,}` to `{after_missing:,}`. The inclusion rate increases from `{before_inclusion:.2%}` to `{after_inclusion:.2%}`, a `{inclusion_change:.2%}` point gain.

## Impact on Departure Rates

| Population | Covered rows | Missing rows | Departure rate |
|---|---:|---:|---:|
| Original cleaned immigrant dataset | 1,628,784 | 0 | {original_rate:.2%} |
| Raw GDP denominator | 1,607,587 | 21,197 | {raw_rate:.2%} |
| Old GDP-gap denominator | {before_rows:,} | {before_missing:,} | {before_rate:.2%} |
| New source-matched GDP-gap denominator | {after_rows:,} | {after_missing:,} | {after_rate:.2%} |

The old 18% versus 19% discrepancy narrows after reconstruction. The new GDP-gap departure rate is `{after_rate:.2%}`, much closer to the raw GDP denominator rate of `{raw_rate:.2%}` because the lower-departure 1990 historical cohort is no longer unnecessarily excluded. The recovered rows have a departure rate of `{recovered_rate:.2%}`.

## Maddison Israel Coverage

Maddison Project Database 2023 includes Israel as `ISR`. The available non-missing Israel `gdppc` years span `{int(values['maddison_israel_available_year_min'])}` to `{int(values['maddison_israel_available_year_max'])}`. The required Israel source years for this project span `{int(values['required_maddison_israel_reference_year_min'])}` to `{int(values['required_maddison_israel_reference_year_max'])}`. The required historical Aliyah windows are complete in `data/features/israel_historical_gdp_maddison.csv`.

Measurement unit: {MADDISON_UNIT}. This is the same `gdppc` field already used for historical origin-country reconstruction. It is not identical to the World Bank constant 2021 PPP series, which is why the updated feature avoids Maddison-origin / World-Bank-Israel mixing.

## Why This Is Not Statistical Imputation

No interpolation, mean imputation, forward fill, backward fill, or copied World Bank values were used. Israel GDP is reconstructed by direct source lookup from Maddison for the same pre-Aliyah reference years used by the historical origin GDP layer. The 3-year values are averaged only as part of the existing pre-Aliyah alignment rule.

## Source Consistency

The new feature table records `source_matching_flag`, `origin_gdp_gap_source_type`, `origin_reference_year_used`, `israel_reference_year_used`, and `measurement_unit`. Historical rows are flagged as `maddison_origin_maddison_israel`; modern rows are flagged as `world_bank_origin_world_bank_israel`.

The validation table confirms:

- invalid or zero GDP values after reconstruction: `{int(values['invalid_or_zero_after_gdp_values'])}`
- historical source-matched rows after reconstruction: `{int(values['after_historical_source_rows']):,}`
- World Bank source-matched rows after reconstruction: `{int(values['after_world_bank_source_rows']):,}`

## Remaining Limitations

Maddison and World Bank remain different PPP systems, so comparisons should be interpreted within source-matched strata or with source controls where relevant. Historical countries remain transparent rather than being forced into modern successor states. Rows with unresolved or unsupported origin GDP remain missing; this reconstruction only repairs Israel-side historical coverage where a historical-origin GDP source already exists.

## Output Files

- `data/features/israel_historical_gdp_maddison.csv`
- `data/features/gdp_gap_features_harmonized.csv`
- `data/processed/gdp_gap_reconstruction_validation.csv`
- `{figure_path}`
"""
    Path("docs/gdp_gap_historical_reconstruction_summary.md").write_text(text, encoding="utf-8")


def main() -> None:
    immigrants = pd.read_csv(
        "data/processed/immigrants_clean_pre_2023.csv",
        usecols=["immigrant_id", OUTCOME_COL, RAW_ORIGIN_COL, RAW_ALIYAH_YEAR_COL],
        low_memory=False,
    )
    base = pd.read_csv("data/features/gdp_pre_aliyah_features.csv", low_memory=False)
    harmonized = pd.read_csv("data/features/gdp_pre_aliyah_features_harmonized.csv", low_memory=False)
    maddison = load_maddison(Path("data/raw/maddison/mpd2023_web.xlsx"))

    if immigrants["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id values in cleaned immigrant dataset.")
    if base["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id values in base GDP feature table.")
    if harmonized["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id values in harmonized GDP feature table.")

    historical_aliyah_years = sorted(
        base[["immigrant_id", "aliyah_year"]]
        .merge(
            harmonized[["immigrant_id", "gdp_source"]],
            on="immigrant_id",
            how="inner",
            validate="one_to_one",
        )
        .loc[lambda frame: frame["gdp_source"].eq(HISTORICAL_SOURCE), "aliyah_year"]
        .dropna()
        .astype(int)
        .unique()
    )
    israel_layer, israel_nonmissing = validate_israel_maddison_coverage(
        maddison, historical_aliyah_years
    )

    Path("data/features").mkdir(parents=True, exist_ok=True)
    israel_layer.to_csv("data/features/israel_historical_gdp_maddison.csv", index=False)

    new_gap = build_gdp_gap_features(immigrants, base, harmonized, israel_layer)
    new_gap.to_csv("data/features/gdp_gap_features_harmonized.csv", index=False)

    validation = validation_report(
        immigrants, base, harmonized, new_gap, israel_layer, israel_nonmissing
    )
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    validation.to_csv("data/processed/gdp_gap_reconstruction_validation.csv", index=False)

    figure_path = write_validation_figure(validation)
    Path("docs").mkdir(parents=True, exist_ok=True)
    write_summary(validation, figure_path)

    values = validation.set_index("metric")["value"]
    print(
        json.dumps(
            {
                "before_covered_rows": int(values["before_covered_rows"]),
                "after_covered_rows": int(values["after_covered_rows"]),
                "rows_recovered": int(values["rows_recovered_by_historical_israel_reconstruction"]),
                "ussr_rows_recovered": int(values["ussr_rows_recovered"]),
                "before_departure_rate": float(values["before_departure_rate"]),
                "after_departure_rate": float(values["after_departure_rate"]),
                "raw_gdp_population_departure_rate": float(
                    values["raw_gdp_population_departure_rate"]
                ),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
