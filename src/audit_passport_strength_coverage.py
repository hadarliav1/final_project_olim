from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
IMMIGRANTS_PATH = ROOT / "data/processed/immigrants_clean_pre_2023.csv"
COUNTRY_MAP_PATH = ROOT / "data/mappings/origin_country_to_iso3.csv"
CURRENT_SAMPLE_PATH = ROOT / "data/processed/passport_strength_redundancy_analysis_sample.csv"
DEMIG_AGG_PATH = ROOT / "data/passport_power/demig/demig_passport_power_1990_2005.csv"
DEMIG_FULL_PATH = ROOT / "data/passport_power/demig/demig_visa_full_edition.xlsx"
OUT = ROOT / "data/processed"
DOC = ROOT / "docs/passport_strength_full_coverage_audit.md"

ALIYAH_COL = "שנת עליה"
ORIGIN_COL = "ארץ מוצא"

HISTORICAL_DEMIG_CODE = {
    'בריה"מ': "USR",
    "יוגוסלביה": "YUG",
    "צ'כוסלובקיה": "CZV",
    "גרמניה המזרחית": "GDR",
    "גרמניה המערבית": "GFR",
}

ENTITY_LABELS = {
    "USSR": ['בריה"מ'],
    "Former USSR": ['בריה"מ'],
    "Yugoslavia": ["יוגוסלביה"],
    "Czechoslovakia": ["צ'כוסלובקיה"],
    "East Germany": ["גרמניה המזרחית"],
    "West Germany": ["גרמניה המערבית"],
}


def load_base() -> pd.DataFrame:
    immigrants = pd.read_csv(
        IMMIGRANTS_PATH,
        usecols=["immigrant_id", ORIGIN_COL, ALIYAH_COL],
        low_memory=False,
    ).rename(columns={ORIGIN_COL: "country_of_origin", ALIYAH_COL: "aliyah_year"})
    mapping = pd.read_csv(
        COUNTRY_MAP_PATH,
        usecols=["origin_country_raw", "origin_country_iso3", "review_category"],
        low_memory=False,
    ).rename(columns={"origin_country_raw": "country_of_origin"})
    mapping = mapping.drop_duplicates("country_of_origin")
    base = immigrants.merge(mapping, on="country_of_origin", how="left", validate="many_to_one")
    base["aliyah_year"] = pd.to_numeric(base["aliyah_year"], errors="coerce").astype("Int64")
    if base["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id values in immigrant base.")
    return base


def current_valid_and_missing(base: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    current = pd.read_csv(CURRENT_SAMPLE_PATH, low_memory=False)
    current = current.rename(columns={"origin_country_raw": "country_of_origin"})
    current["invalid_henley_zero"] = current["passport_strength_source"].eq("Henley") & current[
        "passport_strength_score"
    ].eq(0)
    valid = current.loc[~current["invalid_henley_zero"]].copy()
    valid_ids = set(valid["immigrant_id"])
    current_ids = set(current["immigrant_id"])
    missing = base.loc[~base["immigrant_id"].isin(valid_ids)].copy()
    invalid_ids = set(current.loc[current["invalid_henley_zero"], "immigrant_id"])
    missing["source_type"] = np.select(
        [
            missing["immigrant_id"].isin(invalid_ids),
            ~missing["immigrant_id"].isin(current_ids),
        ],
        [
            "invalid_henley_zero_excluded",
            "not_in_current_passport_analysis_sample",
        ],
        default="other_current_exclusion",
    )
    return valid, missing


def write_missing_outputs(missing: pd.DataFrame) -> None:
    by_country_year = (
        missing.groupby(["country_of_origin", "aliyah_year", "source_type"], dropna=False)
        .agg(count=("immigrant_id", "size"))
        .sort_values("count", ascending=False)
        .reset_index()
    )
    by_country = (
        missing.groupby(["country_of_origin", "source_type"], dropna=False)
        .agg(count=("immigrant_id", "size"), min_year=("aliyah_year", "min"), max_year=("aliyah_year", "max"))
        .sort_values("count", ascending=False)
        .reset_index()
    )
    by_year = (
        missing.groupby(["aliyah_year", "source_type"], dropna=False)
        .agg(count=("immigrant_id", "size"))
        .sort_values("count", ascending=False)
        .reset_index()
    )
    by_country_year.to_csv(OUT / "passport_strength_missing_by_country.csv", index=False)
    by_year.to_csv(OUT / "passport_strength_missing_by_year.csv", index=False)
    by_country.head(30).to_csv(OUT / "passport_strength_top30_missing_origin_countries.csv", index=False)
    by_year.head(30).to_csv(OUT / "passport_strength_top30_missing_aliyah_years.csv", index=False)


def historical_entity_check(base: pd.DataFrame, current_valid: pd.DataFrame) -> pd.DataFrame:
    valid_ids = set(current_valid["immigrant_id"])
    rows = []
    for entity, labels in ENTITY_LABELS.items():
        sub = base.loc[base["country_of_origin"].isin(labels)].copy()
        covered = int(sub["immigrant_id"].isin(valid_ids).sum())
        rows.append(
            {
                "entity": entity,
                "origin_labels": "; ".join(labels),
                "rows": len(sub),
                "covered_rows_current": covered,
                "missing_rows_current": len(sub) - covered,
                "demig_historical_code": HISTORICAL_DEMIG_CODE.get(labels[0]),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "passport_strength_historical_entity_check.csv", index=False)
    return out


def source_breakdown(base: pd.DataFrame, current_valid: pd.DataFrame, current_missing: pd.DataFrame) -> pd.DataFrame:
    source = (
        current_valid.groupby("passport_strength_source", dropna=False)
        .agg(rows=("immigrant_id", "size"), countries=("origin_country_iso3", "nunique"), min_year=("aliyah_year", "min"), max_year=("aliyah_year", "max"))
        .reset_index()
        .rename(columns={"passport_strength_source": "source_type"})
    )
    missing_row = pd.DataFrame(
        [
            {
                "source_type": "missing_or_invalid_current",
                "rows": len(current_missing),
                "countries": current_missing["origin_country_iso3"].nunique(dropna=True),
                "min_year": current_missing["aliyah_year"].min(),
                "max_year": current_missing["aliyah_year"].max(),
            }
        ]
    )
    iata_note = pd.DataFrame(
        [
            {
                "source_type": "IATA TIM",
                "rows": 0,
                "countries": 0,
                "min_year": pd.NA,
                "max_year": pd.NA,
                "note": "IATA TIM is the underlying manual source cited by DEMIG; no standalone IATA feature rows are present in the current analysis sample.",
            }
        ]
    )
    source["note"] = ""
    out = pd.concat([source, missing_row.assign(note=""), iata_note], ignore_index=True)
    out.to_csv(OUT / "passport_strength_source_breakdown.csv", index=False)
    return out


def demig_full_passport_power() -> pd.DataFrame:
    demig = pd.read_excel(DEMIG_FULL_PATH, sheet_name="DEMIG VISA", header=1)
    visa = demig.loc[demig["Policy measure"].astype(str).str.lower().str.strip().eq("visa")].copy()
    id_cols = ["Nationality of traveller", "UN 3-digit code.1"]
    year_cols = [col for col in visa.columns if isinstance(col, (int, np.integer)) and 1990 <= int(col) <= 2014]
    long = visa[id_cols + year_cols].melt(
        id_vars=id_cols,
        value_vars=year_cols,
        var_name="aliyah_year",
        value_name="visa_required",
    )
    long["visa_required"] = pd.to_numeric(long["visa_required"], errors="coerce")
    long = long.dropna(subset=["visa_required"])
    power = (
        long.groupby(["UN 3-digit code.1", "Nationality of traveller", "aliyah_year"], dropna=False)
        .agg(
            passport_strength_score=("visa_required", lambda s: int((s == 0).sum())),
            destination_rows_observed=("visa_required", "size"),
        )
        .reset_index()
        .rename(
            columns={
                "UN 3-digit code.1": "demig_join_code",
                "Nationality of traveller": "demig_nationality",
            }
        )
    )
    power["aliyah_year"] = pd.to_numeric(power["aliyah_year"], errors="coerce").astype("Int64")
    power = power.loc[power["destination_rows_observed"].ge(100)].copy()
    power["source_type_after_reconstruction"] = "DEMIG VISA / IATA TIM"
    duplicates = power.loc[power.duplicated(["demig_join_code", "aliyah_year"], keep=False)].copy()
    if not duplicates.empty:
        duplicates.to_csv(OUT / "passport_strength_demig_duplicate_code_years.csv", index=False)
        power = (
            power.sort_values(
                ["demig_join_code", "aliyah_year", "destination_rows_observed"],
                ascending=[True, True, False],
            )
            .drop_duplicates(["demig_join_code", "aliyah_year"], keep="first")
            .copy()
        )
    return power


def maximum_source_backed_coverage(base: pd.DataFrame, current_valid: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    current_feature = current_valid[
        ["immigrant_id", "passport_strength_score", "passport_strength_source"]
    ].copy()
    current_feature = current_feature.rename(columns={"passport_strength_source": "source_type_after_reconstruction"})
    current_feature["coverage_stage"] = "covered_before"

    power = demig_full_passport_power()
    base_join = base.copy()
    base_join["demig_join_code"] = base_join["origin_country_iso3"]
    hist_mask = base_join["country_of_origin"].isin(HISTORICAL_DEMIG_CODE)
    base_join.loc[hist_mask, "demig_join_code"] = base_join.loc[hist_mask, "country_of_origin"].map(HISTORICAL_DEMIG_CODE)

    missing_base = base_join.loc[~base_join["immigrant_id"].isin(current_feature["immigrant_id"])].copy()
    recovered = missing_base.merge(
        power,
        on=["demig_join_code", "aliyah_year"],
        how="left",
        validate="many_to_one",
    )
    recovered = recovered.loc[recovered["passport_strength_score"].notna()].copy()
    recovered = recovered[
        [
            "immigrant_id",
            "country_of_origin",
            "origin_country_iso3",
            "aliyah_year",
            "demig_join_code",
            "demig_nationality",
            "passport_strength_score",
            "source_type_after_reconstruction",
            "destination_rows_observed",
        ]
    ]
    recovered["coverage_stage"] = "newly_recovered_from_demig_full"

    final_feature = pd.concat(
        [
            current_feature,
            recovered[
                [
                    "immigrant_id",
                    "passport_strength_score",
                    "source_type_after_reconstruction",
                    "coverage_stage",
                ]
            ],
        ],
        ignore_index=True,
    )
    final_feature = final_feature.drop_duplicates("immigrant_id", keep="first")
    if final_feature["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id after reconstruction attempt.")

    metrics = pd.DataFrame(
        [
            {"metric": "total_rows", "value": len(base)},
            {"metric": "coverage_before_rows", "value": len(current_feature)},
            {"metric": "coverage_before_rate", "value": len(current_feature) / len(base)},
            {"metric": "new_rows_recovered", "value": len(recovered)},
            {"metric": "coverage_after_rows", "value": len(final_feature)},
            {"metric": "coverage_after_rate", "value": len(final_feature) / len(base)},
            {"metric": "missing_after_rows", "value": len(base) - len(final_feature)},
            {"metric": "missing_after_rate", "value": 1 - len(final_feature) / len(base)},
        ]
    )
    metrics.to_csv(OUT / "passport_strength_maximum_coverage_summary.csv", index=False)
    recovered.to_csv(OUT / "passport_strength_demig_recovered_rows.csv", index=False)

    after_missing = base.loc[~base["immigrant_id"].isin(final_feature["immigrant_id"])].copy()
    (
        after_missing.groupby(["country_of_origin", "aliyah_year"], dropna=False)
        .agg(count=("immigrant_id", "size"))
        .sort_values("count", ascending=False)
        .reset_index()
        .to_csv(OUT / "passport_strength_remaining_missing_after_reconstruction.csv", index=False)
    )
    return metrics, recovered


def write_summary(
    current_missing: pd.DataFrame,
    historical: pd.DataFrame,
    source_break: pd.DataFrame,
    max_metrics: pd.DataFrame,
    recovered: pd.DataFrame,
) -> None:
    before = max_metrics.loc[max_metrics["metric"].eq("coverage_before_rate"), "value"].iloc[0]
    after = max_metrics.loc[max_metrics["metric"].eq("coverage_after_rate"), "value"].iloc[0]
    recovered_rows = int(max_metrics.loc[max_metrics["metric"].eq("new_rows_recovered"), "value"].iloc[0])
    missing_after = int(max_metrics.loc[max_metrics["metric"].eq("missing_after_rows"), "value"].iloc[0])
    decision = "NO"
    top_country = pd.read_csv(OUT / "passport_strength_top30_missing_origin_countries.csv")
    top_year = pd.read_csv(OUT / "passport_strength_top30_missing_aliyah_years.csv")
    remaining = pd.read_csv(OUT / "passport_strength_remaining_missing_after_reconstruction.csv").head(20)

    DOC.write_text(
        f"""# Passport Strength Full Coverage Audit

## Coverage Breakdown

Current visualization coverage is based on the existing passport redundancy analysis sample after excluding structurally invalid Henley zero rows.

- Current valid rows: {int(max_metrics.loc[max_metrics.metric.eq('coverage_before_rows'), 'value'].iloc[0]):,}
- Current coverage: {before:.2%}
- Current missing/invalid rows: {len(current_missing):,}

Detailed missing outputs:

- `data/processed/passport_strength_missing_by_country.csv`
- `data/processed/passport_strength_missing_by_year.csv`
- `data/processed/passport_strength_top30_missing_origin_countries.csv`
- `data/processed/passport_strength_top30_missing_aliyah_years.csv`

### Top Missing Countries

{top_country.to_string(index=False)}

### Top Missing Years

{top_year.to_string(index=False)}

## Historical Entity Check

{historical.to_string(index=False)}

DEMIG does contain historical nationality-level rows for USSR, Yugoslavia, Czechoslovakia, East Germany, and West Germany. These were not covered in the current passport redundancy sample.

## DEMIG / Henley / IATA Integration Audit

{source_break.to_string(index=False)}

IATA TIM appears as DEMIG's underlying source, not as a standalone integrated feature source in the current project files.

## Maximum Source-Backed Coverage Attempt

Rules used:

- Used current valid passport rows where already source-backed.
- Excluded structurally invalid Henley zero rows.
- Recovered missing rows only from DEMIG historical nationality/country values in the full DEMIG workbook.
- Required broad DEMIG destination coverage (`destination_rows_observed >= 100`) to avoid treating residual post-dissolution one-destination rows as valid historical passport coverage.
- Did not infer from GDP.
- Did not infer from successor states.
- Did not use statistical imputation.

Results:

- Coverage before: {before:.2%}
- Coverage after: {after:.2%}
- New rows recovered: {recovered_rows:,}
- Missing after reconstruction: {missing_after:,}

Recovered rows are saved to `data/processed/passport_strength_demig_recovered_rows.csv`.

### Remaining Missing After Reconstruction

{remaining.to_string(index=False)}

## Decision

Can Passport Strength reach acceptable coverage for full-population thesis use?

**{decision}.**

With source-backed DEMIG reconstruction, coverage reaches {after:.2%}. That is much better than the current 61.43%, and the 1990-1992 Former USSR rows are recoverable from DEMIG using direct historical nationality code `USR`, not successor-state or GDP-based imputation.

However, {missing_after:,} rows remain missing. The remaining uncovered population is systematic, not random: it is dominated by USSR-labeled 1993-1995 records after valid broad DEMIG coverage for `USR` ends, plus smaller uncovered country-year pockets. Under the current rule set, these cannot be repaired without successor-state assumptions, GDP-based inference, or another source. Passport Strength is therefore not acceptable as a full-population core thesis feature yet. It can be used only as a filtered/supplementary mobility-context feature with explicit denominator disclosure, or after an additional source-backed repair of the remaining historical country-years.
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    base = load_base()
    current_valid, current_missing = current_valid_and_missing(base)
    write_missing_outputs(current_missing)
    historical = historical_entity_check(base, current_valid)
    source_break = source_breakdown(base, current_valid, current_missing)
    max_metrics, recovered = maximum_source_backed_coverage(base, current_valid)
    write_summary(current_missing, historical, source_break, max_metrics, recovered)

    print("Passport coverage audit complete")
    print("\nTop 30 missing origin countries:")
    print(pd.read_csv(OUT / "passport_strength_top30_missing_origin_countries.csv").to_string(index=False))
    print("\nTop 30 missing aliyah years:")
    print(pd.read_csv(OUT / "passport_strength_top30_missing_aliyah_years.csv").to_string(index=False))
    print("\nHistorical entity check:")
    print(historical.to_string(index=False))
    print("\nSource breakdown:")
    print(source_break.to_string(index=False))
    print("\nMaximum coverage:")
    print(max_metrics.to_string(index=False))


if __name__ == "__main__":
    main()
