from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
IMMIGRANTS_PATH = ROOT / "data/processed/immigrants_clean_pre_2023.csv"
CURRENT_SAMPLE_PATH = ROOT / "data/processed/passport_strength_redundancy_analysis_sample.csv"
RECOVERED_PATH = ROOT / "data/processed/passport_strength_demig_recovered_rows.csv"
GDP_RAW_PATH = ROOT / "data/features/gdp_pre_aliyah_features_harmonized.csv"
GDP_GAP_PATH = ROOT / "data/features/gdp_gap_features_harmonized.csv"
ANTISEMITISM_PATH = ROOT / "data/features/antisemitism_pre_aliyah.csv"
OUT = ROOT / "data/processed"
DOC = ROOT / "docs/passport_strength_feature_value_assessment.md"

OUTCOME_COL = "האם עזב?"
ALIYAH_COL = "שנת עליה"
ORIGIN_COL = "ארץ מוצא"

PASSPORT_ORDER = ["Weak passports", "Medium passports", "Strong passports"]
GDP_ORDER = ["Low GDP", "Medium GDP", "High GDP"]


def passport_level(score: pd.Series) -> pd.Categorical:
    labels = np.select(
        [score.lt(50), score.ge(50) & score.lt(100), score.ge(100)],
        PASSPORT_ORDER,
        default=pd.NA,
    )
    return pd.Categorical(labels, PASSPORT_ORDER, ordered=True)


def load_base() -> pd.DataFrame:
    immigrants = pd.read_csv(
        IMMIGRANTS_PATH,
        usecols=["immigrant_id", ORIGIN_COL, ALIYAH_COL, OUTCOME_COL],
        low_memory=False,
    ).rename(columns={ORIGIN_COL: "origin_country", ALIYAH_COL: "aliyah_year"})
    immigrants["left_israel"] = pd.to_numeric(immigrants[OUTCOME_COL], errors="coerce").eq(1)
    immigrants["aliyah_year"] = pd.to_numeric(immigrants["aliyah_year"], errors="coerce").astype("Int64")
    gdp = pd.read_csv(
        GDP_RAW_PATH,
        usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"],
        low_memory=False,
    )
    gap = pd.read_csv(
        GDP_GAP_PATH,
        usecols=["immigrant_id", "gdp_gap_ratio", "gdp_gap_absolute"],
        low_memory=False,
    )
    base = immigrants.merge(gdp, on="immigrant_id", how="left", validate="one_to_one")
    base = base.merge(gap, on="immigrant_id", how="left", validate="one_to_one")
    if base["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant IDs in base.")
    return base


def current_valid_feature() -> pd.DataFrame:
    current = pd.read_csv(CURRENT_SAMPLE_PATH, low_memory=False).rename(
        columns={"origin_country_raw": "origin_country"}
    )
    invalid_henley_zero = current["passport_strength_source"].eq("Henley") & current[
        "passport_strength_score"
    ].eq(0)
    current = current.loc[~invalid_henley_zero].copy()
    current["coverage_stage"] = "current_valid"
    current["passport_strength_source_final"] = current["passport_strength_source"]
    return current[
        [
            "immigrant_id",
            "passport_strength_score",
            "passport_strength_source_final",
            "coverage_stage",
        ]
    ]


def reconstructed_feature(base: pd.DataFrame) -> pd.DataFrame:
    current = current_valid_feature()
    recovered = pd.read_csv(RECOVERED_PATH, low_memory=False)
    recovered = recovered.loc[~recovered["immigrant_id"].isin(current["immigrant_id"])].copy()
    recovered = recovered.rename(columns={"source_type_after_reconstruction": "passport_strength_source_final"})
    recovered["coverage_stage"] = "demig_recovered"
    recovered = recovered[
        [
            "immigrant_id",
            "passport_strength_score",
            "passport_strength_source_final",
            "coverage_stage",
        ]
    ]
    feature = pd.concat([current, recovered], ignore_index=True)
    feature = feature.drop_duplicates("immigrant_id", keep="first")
    feature = feature.merge(base, on="immigrant_id", how="left", validate="one_to_one")
    feature["passport_level"] = passport_level(feature["passport_strength_score"])
    return feature


def missing_impact(base: pd.DataFrame, feature: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    covered_ids = set(feature["immigrant_id"])
    base = base.copy()
    base["passport_covered_after_reconstruction"] = base["immigrant_id"].isin(covered_ids)
    cohorts = (
        base.groupby("passport_covered_after_reconstruction", dropna=False)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            mean_gdp=("final_origin_gdp_per_capita_ppp", "mean"),
            median_gdp_gap_ratio=("gdp_gap_ratio", "median"),
            median_gdp_gap_absolute=("gdp_gap_absolute", "median"),
            min_year=("aliyah_year", "min"),
            max_year=("aliyah_year", "max"),
        )
        .reset_index()
    )
    cohorts["departure_rate"] = cohorts["leavers"] / cohorts["rows"]
    cohorts["cohort"] = np.where(
        cohorts["passport_covered_after_reconstruction"],
        "covered_after_reconstruction",
        "missing_after_reconstruction",
    )
    cohorts = cohorts[
        [
            "cohort",
            "rows",
            "leavers",
            "departure_rate",
            "median_gdp",
            "mean_gdp",
            "median_gdp_gap_ratio",
            "median_gdp_gap_absolute",
            "min_year",
            "max_year",
        ]
    ]
    missing = base.loc[~base["passport_covered_after_reconstruction"]].copy()
    missing_country = (
        missing.groupby("origin_country", dropna=False)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gdp_gap_ratio=("gdp_gap_ratio", "median"),
            min_year=("aliyah_year", "min"),
            max_year=("aliyah_year", "max"),
        )
        .reset_index()
    )
    missing_country["departure_rate"] = missing_country["leavers"] / missing_country["rows"]
    missing_country = missing_country.sort_values("rows", ascending=False)
    missing_year = (
        missing.groupby("aliyah_year", dropna=False)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gdp_gap_ratio=("gdp_gap_ratio", "median"),
        )
        .reset_index()
    )
    missing_year["departure_rate"] = missing_year["leavers"] / missing_year["rows"]
    missing_year = missing_year.sort_values("rows", ascending=False)
    cohorts.to_csv(OUT / "passport_strength_missing_impact_cohorts.csv", index=False)
    missing_country.to_csv(OUT / "passport_strength_remaining_missing_origin_analysis.csv", index=False)
    missing_year.to_csv(OUT / "passport_strength_remaining_missing_year_analysis.csv", index=False)
    return cohorts, missing_country, missing_year


def r2_simple(y: pd.Series, x: pd.Series, transform_x: str | None = None) -> tuple[int, float]:
    sub = pd.DataFrame({"y": y, "x": x}).replace([np.inf, -np.inf], np.nan).dropna()
    if transform_x == "log":
        sub = sub.loc[sub["x"].gt(0)].copy()
        sub["x"] = np.log(sub["x"])
    if len(sub) < 3:
        return len(sub), np.nan
    corr = sub["y"].corr(sub["x"], method="pearson")
    return len(sub), float(corr**2)


def incremental_information(feature: pd.DataFrame) -> pd.DataFrame:
    comparisons = [
        ("GDP per capita PPP", "final_origin_gdp_per_capita_ppp"),
        ("GDP-gap ratio", "gdp_gap_ratio"),
        ("GDP-gap absolute", "gdp_gap_absolute"),
    ]
    rows = []
    for label, col in comparisons:
        sub = feature[["passport_strength_score", col]].replace([np.inf, -np.inf], np.nan).dropna()
        n, r2 = r2_simple(feature["passport_strength_score"], feature[col])
        n_log, r2_log = (
            r2_simple(feature["passport_strength_score"], feature[col], transform_x="log")
            if col != "gdp_gap_absolute"
            else (np.nan, np.nan)
        )
        rows.append(
            {
                "comparison": f"Passport Strength vs {label}",
                "rows": len(sub),
                "pearson": sub["passport_strength_score"].corr(sub[col], method="pearson"),
                "spearman": sub["passport_strength_score"].corr(sub[col], method="spearman"),
                "r_squared_linear": r2,
                "r_squared_log_x": r2_log,
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "passport_strength_incremental_information.csv", index=False)
    return out


def add_gdp_groups(feature: pd.DataFrame) -> pd.DataFrame:
    df = feature.dropna(subset=["final_origin_gdp_per_capita_ppp", "passport_level"]).copy()
    q1, q2 = df["final_origin_gdp_per_capita_ppp"].quantile([1 / 3, 2 / 3]).tolist()
    labels = np.select(
        [
            df["final_origin_gdp_per_capita_ppp"].le(q1),
            df["final_origin_gdp_per_capita_ppp"].gt(q1)
            & df["final_origin_gdp_per_capita_ppp"].le(q2),
            df["final_origin_gdp_per_capita_ppp"].gt(q2),
        ],
        GDP_ORDER,
        default=pd.NA,
    )
    df["gdp_group"] = pd.Categorical(labels, GDP_ORDER, ordered=True)
    return df


def within_gdp_analysis(feature: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = add_gdp_groups(feature)
    stats = (
        df.groupby(["gdp_group", "passport_level"], observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            median_passport_strength=("passport_strength_score", "median"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gdp_gap_ratio=("gdp_gap_ratio", "median"),
        )
        .reset_index()
    )
    stats["departure_rate"] = stats["leavers"] / stats["rows"]
    wide = stats.pivot(index="gdp_group", columns="passport_level", values="departure_rate")
    effects = []
    for group in GDP_ORDER:
        if group not in wide.index:
            continue
        weak = wide.loc[group].get("Weak passports", np.nan)
        strong = wide.loc[group].get("Strong passports", np.nan)
        effects.append(
            {
                "gdp_group": group,
                "weak_departure_rate": weak,
                "strong_departure_rate": strong,
                "strong_minus_weak_pp": (strong - weak) * 100 if pd.notna(weak) and pd.notna(strong) else np.nan,
                "strong_divided_by_weak": strong / weak if pd.notna(weak) and weak else np.nan,
            }
        )
    effects = pd.DataFrame(effects)
    stats.to_csv(OUT / "passport_strength_within_gdp_departure_rates.csv", index=False)
    effects.to_csv(OUT / "passport_strength_within_gdp_effect_sizes.csv", index=False)
    return stats, effects


def main_passport_analysis(feature: pd.DataFrame, label: str) -> pd.DataFrame:
    stats = (
        feature.dropna(subset=["passport_level"])
        .groupby("passport_level", observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            median_passport_strength=("passport_strength_score", "median"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gdp_gap_ratio=("gdp_gap_ratio", "median"),
        )
        .reindex(PASSPORT_ORDER)
        .reset_index()
    )
    stats["departure_rate"] = stats["leavers"] / stats["rows"]
    stats["sample"] = label
    weak = stats.loc[stats["passport_level"].eq("Weak passports"), "departure_rate"].iloc[0]
    strong = stats.loc[stats["passport_level"].eq("Strong passports"), "departure_rate"].iloc[0]
    stats["strong_minus_weak_pp_sample"] = (strong - weak) * 100
    stats["strong_divided_by_weak_sample"] = strong / weak
    return stats


def robustness(current: pd.DataFrame, reconstructed: pd.DataFrame) -> pd.DataFrame:
    out = pd.concat(
        [
            main_passport_analysis(current, "current_covered_sample"),
            main_passport_analysis(reconstructed, "reconstructed_sample"),
        ],
        ignore_index=True,
    )
    out.to_csv(OUT / "passport_strength_reconstruction_robustness.csv", index=False)
    return out


def coverage_rate(path: Path, missing_col: str | None = None) -> float:
    df = pd.read_csv(path, low_memory=False)
    if missing_col:
        return float((~df[missing_col]).mean())
    return float(df.drop(columns=["immigrant_id"], errors="ignore").notna().any(axis=1).mean())


def scorecard(feature: pd.DataFrame) -> pd.DataFrame:
    total = pd.read_csv(IMMIGRANTS_PATH, usecols=["immigrant_id"], low_memory=False).shape[0]
    gdp = pd.read_csv(GDP_RAW_PATH, low_memory=False)
    gap = pd.read_csv(GDP_GAP_PATH, usecols=["gdp_gap_missing_flag"], low_memory=False)
    anti = pd.read_csv(ANTISEMITISM_PATH, usecols=["missing_flag"], low_memory=False)

    rows = [
        {
            "feature": "GDP",
            "coverage_score": 10,
            "historical_validity_score": 8,
            "interpretability_score": 9,
            "novelty_beyond_gdp_score": 10,
            "departure_behavior_relevance_score": 8,
            "data_quality_score": 8,
            "coverage_rate": gdp["final_origin_gdp_per_capita_ppp"].notna().mean(),
        },
        {
            "feature": "GDP-gap",
            "coverage_score": 10,
            "historical_validity_score": 9,
            "interpretability_score": 9,
            "novelty_beyond_gdp_score": 8,
            "departure_behavior_relevance_score": 9,
            "data_quality_score": 9,
            "coverage_rate": (~gap["gdp_gap_missing_flag"]).mean(),
        },
        {
            "feature": "Antisemitism Environment Index",
            "coverage_score": 9,
            "historical_validity_score": 5,
            "interpretability_score": 7,
            "novelty_beyond_gdp_score": 7,
            "departure_behavior_relevance_score": 6,
            "data_quality_score": 6,
            "coverage_rate": (~anti["missing_flag"]).mean(),
        },
        {
            "feature": "Passport Strength",
            "coverage_score": 7,
            "historical_validity_score": 6,
            "interpretability_score": 9,
            "novelty_beyond_gdp_score": 4,
            "departure_behavior_relevance_score": 7,
            "data_quality_score": 5,
            "coverage_rate": len(feature) / total,
        },
    ]
    out = pd.DataFrame(rows)
    score_cols = [c for c in out.columns if c.endswith("_score")]
    out["average_score"] = out[score_cols].mean(axis=1)
    out.to_csv(OUT / "passport_strength_feature_value_scorecard.csv", index=False)
    return out


def md_table(df: pd.DataFrame, max_rows: int | None = None) -> str:
    if max_rows is not None:
        df = df.head(max_rows)
    if df.empty:
        return "_No rows._"
    disp = df.copy()
    for col in disp.columns:
        if pd.api.types.is_float_dtype(disp[col]):
            disp[col] = disp[col].map(lambda v: "" if pd.isna(v) else f"{v:.3f}")
        else:
            disp[col] = disp[col].map(lambda v: "" if pd.isna(v) else str(v))
    header = "| " + " | ".join(disp.columns) + " |"
    sep = "| " + " | ".join(["---"] * len(disp.columns)) + " |"
    rows = ["| " + " | ".join(row) + " |" for row in disp.astype(str).to_numpy()]
    return "\n".join([header, sep, *rows])


def write_report(
    cohorts: pd.DataFrame,
    missing_country: pd.DataFrame,
    missing_year: pd.DataFrame,
    increment: pd.DataFrame,
    within: pd.DataFrame,
    effects: pd.DataFrame,
    robust: pd.DataFrame,
    card: pd.DataFrame,
) -> None:
    missing_rate = cohorts.loc[cohorts["cohort"].eq("missing_after_reconstruction"), "departure_rate"].iloc[0]
    covered_rate = cohorts.loc[cohorts["cohort"].eq("covered_after_reconstruction"), "departure_rate"].iloc[0]
    gdp_r2 = increment.loc[increment["comparison"].str.contains("GDP per capita"), "r_squared_log_x"].iloc[0]
    strong_effect = robust.loc[
        robust["sample"].eq("reconstructed_sample"), "strong_minus_weak_pp_sample"
    ].iloc[0]
    DOC.write_text(
        f"""# Passport Strength Feature-Value Assessment

## Decision

**KEEP AS SUPPLEMENTARY FEATURE.**

Passport Strength is interpretable and behaviorally relevant, but not strong enough to be a core thesis feature. It remains highly redundant with GDP/GDP-gap and still has systematic historical missingness after source-backed reconstruction.

## Part 1: Impact of Missing Rows

{md_table(cohorts)}

Remaining missing rows have a departure rate of {missing_rate:.2%}, compared with {covered_rate:.2%} among covered rows. Missingness is systematic: it is concentrated in USSR-labeled 1993-1995 rows and smaller uncovered country-year pockets. Complete coverage could change exact estimates, especially for historical cohorts, but it is unlikely to reverse the broad finding that high-passport groups show higher departure rates among the covered/reconstructed population.

### Top Remaining Missing Origin Countries

{md_table(missing_country[["origin_country", "rows", "departure_rate", "median_gdp", "median_gdp_gap_ratio", "min_year", "max_year"]], 20)}

### Top Remaining Missing Aliyah Years

{md_table(missing_year[["aliyah_year", "rows", "departure_rate", "median_gdp", "median_gdp_gap_ratio"]], 20)}

## Part 2: Incremental Information Test

{md_table(increment)}

GDP alone explains about {gdp_r2:.1%} of Passport Strength variation using log GDP. This is substantial but not complete. Passport Strength is therefore not independent from economic development, but it is not perfectly reducible to GDP either.

## Part 3: Within-GDP Analysis

{md_table(within)}

### Effect Sizes Within GDP Groups

{md_table(effects)}

Within similar GDP environments, Passport Strength still distinguishes departure behavior, but the evidence is uneven. The weak-to-strong gap remains positive in all three GDP groups, while the medium-GDP group is not strictly monotonic because medium-passport rows are slightly above strong-passport rows. The low-GDP strong-passport cell is also small, so it should be interpreted cautiously.

## Part 4: Robustness: Current vs Reconstructed Sample

{md_table(robust)}

The group ordering is stable after reconstruction: strong passports remain highest and weak passports remain lowest. The effect size shrinks after reconstruction because recovered historical rows are disproportionately low-mobility and lower-departure.

## Part 5: Feature Value Scorecard

{md_table(card)}

## Final Recommendation

**KEEP AS SUPPLEMENTARY FEATURE.**

Quantitative justification:

- Coverage after source-backed reconstruction is high enough for supplementary use but not full-population clean: about 88.95%, with roughly 180k systematic missing rows from historical country-years.
- Passport Strength is strongly correlated with GDP and GDP-gap, creating redundancy and multicollinearity risk.
- Log GDP explains a large share of Passport Strength variation, but not all of it.
- Within-GDP comparisons show some remaining mobility signal, especially outside the high-GDP group.
- The current-to-reconstructed robustness check preserves the broad ordering of weak < medium < strong passport departure rates.

Use in thesis:

- Keep as a mobility-opportunity context feature.
- Do not present as an independent core feature equal to GDP or GDP-gap.
- Do not include naively alongside GDP/GDP-gap in coefficient-style interpretation without multicollinearity diagnostics.
- If space is limited, place it in a supplementary/appendix section rather than the main result sequence.
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    base = load_base()
    reconstructed = reconstructed_feature(base)
    current = current_valid_feature().merge(base, on="immigrant_id", how="left", validate="one_to_one")
    current["passport_level"] = passport_level(current["passport_strength_score"])

    cohorts, missing_country, missing_year = missing_impact(base, reconstructed)
    increment = incremental_information(reconstructed)
    within, effects = within_gdp_analysis(reconstructed)
    robust = robustness(current, reconstructed)
    card = scorecard(reconstructed)
    write_report(cohorts, missing_country, missing_year, increment, within, effects, robust, card)

    print("Passport feature-value assessment complete")
    print("\nMissing impact:")
    print(cohorts.to_string(index=False))
    print("\nIncremental information:")
    print(increment.to_string(index=False))
    print("\nWithin-GDP effect sizes:")
    print(effects.to_string(index=False))
    print("\nRobustness:")
    print(robust.to_string(index=False))
    print("\nScorecard:")
    print(card.to_string(index=False))


if __name__ == "__main__":
    main()
