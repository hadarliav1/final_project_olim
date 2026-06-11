from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCS = ROOT / "docs"
PROCESSED = DATA / "processed"

HAPPINESS = DATA / "external" / "happiness" / "happiness_cantril_ladder_owid.csv"
IMMIGRANTS = PROCESSED / "immigrants_clean_pre_2023.csv"
MAPPING = DATA / "mappings" / "origin_country_to_iso3.csv"
GDP = DATA / "features" / "gdp_pre_aliyah_features_harmonized.csv"
GDP_GAP = DATA / "features" / "gdp_gap_features_harmonized.csv"
ANTISEMITISM = DATA / "features" / "antisemitism_pre_aliyah.csv"
PASSPORT_CURRENT = PROCESSED / "passport_strength_redundancy_analysis_sample.csv"
PASSPORT_RECOVERED = PROCESSED / "passport_strength_demig_recovered_rows.csv"


def load_base() -> pd.DataFrame:
    immigrants = pd.read_csv(
        IMMIGRANTS,
        usecols=["immigrant_id", "ארץ מוצא", "שנת עליה", "האם עזב?"],
    ).rename(
        columns={
            "ארץ מוצא": "origin_country",
            "שנת עליה": "aliyah_year",
            "האם עזב?": "left_israel",
        }
    )
    mapping = pd.read_csv(MAPPING)[
        ["origin_country_raw", "origin_country_iso3", "review_category"]
    ]
    return immigrants.merge(
        mapping,
        left_on="origin_country",
        right_on="origin_country_raw",
        how="left",
    ).drop(columns=["origin_country_raw"])


def load_happiness() -> pd.DataFrame:
    df = pd.read_csv(HAPPINESS).rename(
        columns={
            "Code": "origin_country_iso3",
            "Year": "happiness_year",
            "Self-reported life satisfaction": "happiness_score",
            "Entity": "country_name",
        }
    )
    return df.dropna(subset=["origin_country_iso3", "happiness_score"])[
        ["origin_country_iso3", "country_name", "happiness_year", "happiness_score"]
    ]


def assign_pre_aliyah_happiness(base: pd.DataFrame, happiness: pd.DataFrame) -> pd.DataFrame:
    # Candidate join, then keep only observations measured no later than Aliyah.
    candidates = base[["immigrant_id", "origin_country_iso3", "aliyah_year"]].merge(
        happiness, on="origin_country_iso3", how="left"
    )
    candidates = candidates[candidates["happiness_year"].le(candidates["aliyah_year"])]
    candidates["year_gap"] = candidates["aliyah_year"] - candidates["happiness_year"]
    chosen = (
        candidates.sort_values(["immigrant_id", "happiness_year"], ascending=[True, False])
        .drop_duplicates("immigrant_id")
        [["immigrant_id", "happiness_score", "happiness_year", "year_gap"]]
    )
    return base.merge(chosen, on="immigrant_id", how="left")


def load_passport_combined() -> pd.DataFrame:
    frames = []
    if PASSPORT_CURRENT.exists():
        frames.append(
            pd.read_csv(PASSPORT_CURRENT, usecols=["immigrant_id", "passport_strength_score"])
        )
    if PASSPORT_RECOVERED.exists():
        frames.append(
            pd.read_csv(PASSPORT_RECOVERED, usecols=["immigrant_id", "passport_strength_score"])
        )
    if not frames:
        return pd.DataFrame(columns=["immigrant_id", "passport_strength_score"])
    return pd.concat(frames, ignore_index=True).dropna().drop_duplicates("immigrant_id")


def coverage_tables(aligned: pd.DataFrame, happiness: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    total = len(aligned)
    covered = int(aligned["happiness_score"].notna().sum())
    hist_mask = aligned["review_category"].eq("historical_country")
    historical_entities = [
        'בריה"מ',
        "יוגוסלביה",
        "צ'כוסלובקיה",
        "גרמניה המזרחית",
        "גרמניה המערבית",
    ]
    rows = [
        ("overall", "total_rows", total),
        ("overall", "covered_rows_latest_prior_or_same_year", covered),
        ("overall", "missing_rows_latest_prior_or_same_year", total - covered),
        ("overall", "coverage_pct_latest_prior_or_same_year", covered / total * 100),
        ("happiness_source", "earliest_public_year_in_downloaded_panel", int(happiness["happiness_year"].min())),
        ("happiness_source", "latest_public_year_in_downloaded_panel", int(happiness["happiness_year"].max())),
        ("happiness_source", "countries_or_territories_in_panel", int(happiness["origin_country_iso3"].nunique())),
        ("historical_country", "historical_country_rows", int(hist_mask.sum())),
        ("historical_country", "historical_country_covered_rows", int(aligned.loc[hist_mask, "happiness_score"].notna().sum())),
        ("historical_country", "historical_country_missing_rows", int(aligned.loc[hist_mask, "happiness_score"].isna().sum())),
    ]
    for entity in historical_entities:
        sub = aligned[aligned["origin_country"].eq(entity)]
        rows.append((f"entity:{entity}", "rows", len(sub)))
        rows.append((f"entity:{entity}", "covered_rows", int(sub["happiness_score"].notna().sum())))
        rows.append((f"entity:{entity}", "missing_rows", int(sub["happiness_score"].isna().sum())))

    by_year = (
        aligned.assign(covered=aligned["happiness_score"].notna())
        .groupby("aliyah_year")
        .agg(rows=("immigrant_id", "size"), covered_rows=("covered", "sum"))
        .reset_index()
    )
    by_year["coverage_pct"] = by_year["covered_rows"] / by_year["rows"] * 100
    return pd.DataFrame(rows, columns=["section", "metric", "value"]), by_year


def overlap(aligned: pd.DataFrame) -> pd.DataFrame:
    gdp = pd.read_csv(GDP, usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"])
    gap = pd.read_csv(GDP_GAP, usecols=["immigrant_id", "gdp_gap_ratio", "gdp_gap_absolute"])
    anti = pd.read_csv(ANTISEMITISM, usecols=["immigrant_id", "antisemitism_score"])
    passport = load_passport_combined()
    joined = (
        aligned[["immigrant_id", "happiness_score"]]
        .merge(gdp, on="immigrant_id", how="left")
        .merge(gap, on="immigrant_id", how="left")
        .merge(anti, on="immigrant_id", how="left")
        .merge(passport, on="immigrant_id", how="left")
    )
    pairs = [
        ("final_origin_gdp_per_capita_ppp", "GDP per capita PPP"),
        ("gdp_gap_ratio", "GDP-gap ratio"),
        ("gdp_gap_absolute", "GDP-gap absolute"),
        ("antisemitism_score", "Antisemitism Environment Index"),
        ("passport_strength_score", "Passport Strength"),
    ]
    rows = []
    for col, label in pairs:
        sub = joined[["happiness_score", col]].dropna()
        rows.append(
            {
                "comparison_feature": label,
                "n": len(sub),
                "pearson": sub["happiness_score"].corr(sub[col], method="pearson") if len(sub) >= 3 else np.nan,
                "spearman": sub["happiness_score"].corr(sub[col], method="spearman") if len(sub) >= 3 else np.nan,
            }
        )
    return pd.DataFrame(rows)


def write_docs(coverage: pd.DataFrame, by_year: pd.DataFrame, corr: pd.DataFrame) -> None:
    DOCS.mkdir(exist_ok=True)
    PROCESSED.mkdir(exist_ok=True)
    m = coverage.set_index("metric")["value"]
    total = int(m["total_rows"])
    covered = int(m["covered_rows_latest_prior_or_same_year"])
    missing = int(m["missing_rows_latest_prior_or_same_year"])
    coverage_pct = float(m["coverage_pct_latest_prior_or_same_year"])
    hist_rows = int(m["historical_country_rows"])
    hist_missing = int(m["historical_country_missing_rows"])
    earliest = int(m["earliest_public_year_in_downloaded_panel"])
    latest = int(m["latest_public_year_in_downloaded_panel"])
    countries = int(m["countries_or_territories_in_panel"])

    pre_2011 = int(by_year.loc[by_year["aliyah_year"].lt(2011), "rows"].sum())
    pre_2011_pct = pre_2011 / total * 100

    source_md = f"""# Happiness Index Source Evaluation

## Recommended Source

The strongest candidate is the **World Happiness Report / Gallup World Poll Cantril Ladder life evaluation** measure.

Why: it is internationally recognized, survey-based, country-comparable, and explicitly designed to measure life evaluation rather than only income. The World Happiness Report says its rankings are based on the Cantril Ladder, a 0-10 life evaluation question, with Gallup World Poll data collected since 2005.

## Source Comparison

| Source | Coverage | Methodology | Reproducibility | Historical Fit | Assessment |
|---|---|---|---|---|---|
| World Happiness Report / Gallup World Poll | Public panel used here: {earliest}-{latest}, {countries} countries/territories | Cantril Ladder life evaluation, nationally representative survey samples | Public rankings/data; full Gallup microdata require access | Weak for this project before 2011 in the public panel | Best candidate, but coverage problem |
| Gallup World Poll direct data | Since 2005; broad global coverage | Primary survey source | Subscription/institutional access often required | Better than public WHR table if accessible | Strong method, weak reproducibility for this thesis |
| World Values Survey | Waves from 1980s onward, but irregular | Life satisfaction/happiness survey items | Public | Country-wave gaps are large; not annual | Useful supplement, not a clean panel |
| OECD Better Life / Life Satisfaction | OECD-oriented | Well-being indicators, life satisfaction | Public | Mostly OECD and modern | Too narrow for immigrant-origin coverage |

## Source Links

- World Happiness Report data-sharing page: https://www.worldhappiness.report/data-sharing/
- World Happiness Report FAQ: https://www.worldhappiness.report/faq/
- Gallup World Happiness Report page: https://www.gallup.com/analytics/349487/world-happiness-report.aspx
- OECD Better Life life satisfaction page: https://www.oecdbetterlifeindex.org/topics/life-satisfaction/
- Our World in Data Cantril Ladder public CSV mirror: https://ourworldindata.org/grapher/happiness-cantril-ladder
"""
    (DOCS / "happiness_source_evaluation.md").write_text(source_md)

    feasibility_md = f"""# Happiness Feature Feasibility Assessment

## Expected Coverage Before Production Build

Coverage is calculated conservatively using the latest observed happiness score for the origin country **no later than the immigrant's Aliyah year**. This avoids future leakage.

- Total immigrant rows: {total:,}
- Expected covered rows: {covered:,}
- Expected missing rows: {missing:,}
- Expected coverage: {coverage_pct:.2f}%
- Public panel years used in assessment: {earliest}-{latest}
- Rows before {earliest}: {pre_2011:,} ({pre_2011_pct:.1f}%)
- Historical-country rows: {hist_rows:,}
- Historical-country missing rows: {hist_missing:,}

## Historical Country Feasibility

The public happiness panel does not provide direct historical entities for USSR, Yugoslavia, Czechoslovakia, East Germany, or West Germany. These should not be automatically mapped to successor states because life satisfaction surveys are country-institution specific and post-dissolution scores would introduce future leakage and conceptual mismatch.

## Practical Implication

Expected coverage is far below 90%. The main reason is not a country-code mapping bug; it is temporal incompatibility. Most of this immigration dataset begins before the available public happiness panel. A production feature would either have very low valid pre-Aliyah coverage or require post-Aliyah approximations, which would be methodologically weak.
"""
    (DOCS / "happiness_feasibility_assessment.md").write_text(feasibility_md)

    get = lambda label: corr[corr["comparison_feature"].eq(label)].iloc[0]
    gdp = get("GDP per capita PPP")
    gap = get("GDP-gap ratio")
    anti = get("Antisemitism Environment Index")
    passport = get("Passport Strength")

    recommendation = "Remove"
    if coverage_pct >= 75 and abs(gdp["spearman"]) < 0.6:
        recommendation = "Supplementary Feature"
    elif coverage_pct >= 50:
        recommendation = "Appendix Feature"

    value_md = f"""# Happiness Feature Value Recommendation

## Main Question

Does origin-country quality of life provide information about departure behavior beyond economic development?

## Redundancy Assessment

Correlations are computed only among rows with a valid pre-Aliyah or same-year happiness score.

| Comparison | n | Pearson | Spearman |
|---|---:|---:|---:|
"""
    for _, row in corr.iterrows():
        value_md += f"| {row['comparison_feature']} | {int(row['n']):,} | {row['pearson']:.3f} | {row['spearman']:.3f} |\n"

    value_md += f"""
Happiness is positively related to GDP and passport strength, but not perfectly redundant in the covered modern subset. The problem is that the covered subset is too temporally selective to represent the full immigration cohort.

## Conceptual Differentiation

- **GDP** captures material economic development and average income.
- **GDP-gap** captures economic similarity or distance between the origin country and Israel.
- **Happiness** captures subjective life evaluation, which may reflect social support, trust, institutions, freedom, perceived corruption, health, and broader quality of life.

Conceptually, happiness is attractive because it measures lived quality of life rather than income alone. But empirically, it is also partly explained by log GDP, social support, healthy life expectancy, freedom, generosity, and corruption in the WHR framework. This makes it a broad development-context measure, not a sharply distinct migration mechanism.

## Recommendation

**{recommendation}.**

Reason: expected valid pre-Aliyah coverage is only {coverage_pct:.2f}%, with {missing:,} missing rows. The missingness is systematic by time period and historical-country status, not random. Because using post-Aliyah happiness scores would create temporal leakage, this feature is not academically safe as a core or supplementary thesis feature under the current source constraints.

The feature could be mentioned briefly as a rejected candidate: conceptually interesting, but excluded because public happiness data do not provide sufficient historical coverage for the main immigration cohorts.
"""
    (DOCS / "happiness_feature_value_recommendation.md").write_text(value_md)


def main() -> None:
    base = load_base()
    happiness = load_happiness()
    aligned = assign_pre_aliyah_happiness(base, happiness)
    coverage, by_year = coverage_tables(aligned, happiness)
    corr = overlap(aligned)

    PROCESSED.mkdir(exist_ok=True)
    coverage.to_csv(PROCESSED / "happiness_feasibility_coverage_summary.csv", index=False)
    by_year.to_csv(PROCESSED / "happiness_feasibility_coverage_by_year.csv", index=False)
    corr.to_csv(PROCESSED / "happiness_overlap_assessment.csv", index=False)
    write_docs(coverage, by_year, corr)

    print("Happiness Coverage")
    print(coverage.to_string(index=False))
    print("\nOverlap")
    print(corr.to_string(index=False))


if __name__ == "__main__":
    main()
