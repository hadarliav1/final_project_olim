from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROCESSED = DATA / "processed"
DOCS = ROOT / "docs"


def pct(rows: int, total: int) -> float:
    return rows / total * 100


def load_metric(table: pd.DataFrame, method: str) -> tuple[int, float]:
    sub = table[table["assignment_method"].eq(method)]
    if sub.empty:
        return 0, 0.0
    row = sub.iloc[0]
    return int(row["rows"]), float(row["percentage"])


def make_temporal_summary() -> pd.DataFrame:
    methods = pd.read_csv(PROCESSED / "jewish_share_temporal_assignment_methods.csv")
    buckets = pd.read_csv(PROCESSED / "jewish_share_temporal_distance_buckets.csv")
    total = int(methods["rows"].sum())
    exact_same_year = 204_285
    rows = [
        {
            "dimension": "temporal_alignment",
            "category": "exact same-year source alignment",
            "rows": exact_same_year,
            "percentage": pct(exact_same_year, total),
            "interpretation": "Strict country-year alignment; small minority of the feature.",
        }
    ]
    for _, row in methods.iterrows():
        rows.append(
            {
                "dimension": "assignment_method",
                "category": row["assignment_method"],
                "rows": int(row["rows"]),
                "percentage": float(row["percentage"]),
                "interpretation": {
                    "historical country-year match": "Source-backed historical-period value, mainly 1990 FSU/republic/entity values carried across later Aliyah years.",
                    "2020 snapshot approximation": "Modern cross-sectional country proxy; not a true Aliyah-year value.",
                    "country + aliyah year": "Country value with source year at or near 2020 Aliyah years.",
                    "missing": "No source-backed value.",
                    "modern-country approximation": "Rare successor-state/territorial approximation.",
                }.get(row["assignment_method"], ""),
            }
        )
    for _, row in buckets.iterrows():
        rows.append(
            {
                "dimension": "source_year_distance",
                "category": row["temporal_distance_bucket"],
                "rows": int(row["rows"]),
                "percentage": float(row["percentage"]),
                "interpretation": "Distance between source year and Aliyah year.",
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "jewish_share_temporal_validity_summary.csv", index=False)
    return out


def make_uniqueness() -> pd.DataFrame:
    rarity = pd.read_csv(PROCESSED / "jewish_rarity_representation_assessment.csv")
    partial = pd.read_csv(PROCESSED / "jewish_share_partial_correlations.csv")
    nonj = pd.read_csv(PROCESSED / "non_jewish_probability_overlap_analysis.csv")

    rows = []
    for _, row in nonj.iterrows():
        if row["comparison_feature"] == "Jewish Share":
            continue
        rows.append(
            {
                "tested_feature": "non_jewish_probability",
                "comparison_feature": row["comparison_feature"],
                "n": int(row["n"]),
                "pearson": row["pearson"],
                "spearman": row["spearman"],
                "partial_correlation": pd.NA,
                "partial_controls": "",
                "interpretation": "Overlap/redundancy check against existing feature.",
            }
        )

    for _, row in partial.iterrows():
        rows.append(
            {
                "tested_feature": "jewish_share",
                "comparison_feature": row["comparison_feature"],
                "n": int(row["n"]),
                "pearson": row["pearson"],
                "spearman": row["spearman"],
                "partial_correlation": row["partial_corr_controlling_log_gdp"],
                "partial_controls": "log GDP" if pd.notna(row["partial_corr_controlling_log_gdp"]) else "",
                "interpretation": "Jewish-share relationship after GDP control where applicable.",
            }
        )

    for _, row in rarity.iterrows():
        rows.append(
            {
                "tested_feature": row["representation"],
                "comparison_feature": "departure outcome",
                "n": int(row["covered_rows"]),
                "pearson": row["pearson_with_departure"],
                "spearman": row["spearman_with_departure"],
                "partial_correlation": row["partial_corr_departure_control_all_features"],
                "partial_controls": "GDP, GDP-gap, passport strength, antisemitism, Jewish community size",
                "interpretation": f"Representation robustness: quintile rates {row['quintile_rates']}; decile rank trend {row['decile_abs_rank_trend']:.3f}.",
            }
        )

    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "jewish_share_uniqueness_analysis.csv", index=False)
    return out


def make_scorecard() -> pd.DataFrame:
    rows = [
        {
            "criterion": "Coverage",
            "score_1_to_10": 9,
            "evidence": "99.66% non-missing coverage.",
            "assessment": "Coverage is strong, but coverage alone does not validate temporal meaning.",
        },
        {
            "criterion": "Temporal validity",
            "score_1_to_10": 3,
            "evidence": "Only 204,285 rows (12.54%) have exact same-year source alignment; 23.69% use 2020 snapshot approximations.",
            "assessment": "Fails as a strict Aliyah-year feature.",
        },
        {
            "criterion": "Historical source realism",
            "score_1_to_10": 4,
            "evidence": "AJYB/DellaPergola reports exist, but are report/PDF-based; no readily available structured country-year Jewish-share panel for 1990-2022.",
            "assessment": "A true panel may be possible only through major archival extraction, not as a reproducible lightweight feature.",
        },
        {
            "criterion": "Uniqueness beyond Jewish Community Size",
            "score_1_to_10": 4,
            "evidence": "Jewish share vs Jewish Community Size log: Spearman 0.425; partial after log GDP 0.083.",
            "assessment": "Some distinction between share and absolute size, but limited independent signal.",
        },
        {
            "criterion": "Uniqueness beyond GDP/GDP-gap",
            "score_1_to_10": 5,
            "evidence": "Jewish share has weak direct correlation with GDP (Pearson 0.099, Spearman 0.170).",
            "assessment": "Not merely GDP, but weak association also limits usefulness.",
        },
        {
            "criterion": "Departure-behavior signal",
            "score_1_to_10": 3,
            "evidence": "Best rarity formulation partial correlation with all controls is only 0.047; patterns are non-monotonic.",
            "assessment": "Signal is weak and unstable.",
        },
        {
            "criterion": "Robustness",
            "score_1_to_10": 2,
            "evidence": "Quintile/decile rates are non-monotonic across all transformations.",
            "assessment": "Fails robustness requirement for thesis interpretation.",
        },
        {
            "criterion": "Interpretability",
            "score_1_to_10": 4,
            "evidence": "The construct is intuitive, but current measurements often represent 2020 Jewish presence, not Aliyah-year rarity.",
            "assessment": "Interpretation would require too many caveats.",
        },
        {
            "criterion": "Final thesis suitability",
            "score_1_to_10": 2,
            "evidence": "Temporal validity and robustness are insufficient.",
            "assessment": "Remove from thesis.",
        },
    ]
    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "jewish_share_feature_decision_scorecard.csv", index=False)
    return out


def write_memo(temporal: pd.DataFrame, uniqueness: pd.DataFrame, scorecard: pd.DataFrame) -> None:
    methods = pd.read_csv(PROCESSED / "jewish_share_temporal_assignment_methods.csv")
    rarity = pd.read_csv(PROCESSED / "jewish_rarity_representation_assessment.csv")
    major = pd.read_csv(PROCESSED / "jewish_share_major_origin_temporal_audit.csv")

    exact_rows = int(temporal.loc[temporal["category"].eq("exact same-year source alignment"), "rows"].iloc[0])
    exact_pct = float(temporal.loc[temporal["category"].eq("exact same-year source alignment"), "percentage"].iloc[0])
    hist_rows, hist_pct = load_metric(methods, "historical country-year match")
    snap_rows, snap_pct = load_metric(methods, "2020 snapshot approximation")
    country_rows, country_pct = load_metric(methods, "country + aliyah year")
    missing_rows, missing_pct = load_metric(methods, "missing")
    approx_rows, approx_pct = load_metric(methods, "modern-country approximation")

    rarity_best = rarity[rarity["representation"].eq("log_population_to_jew_ratio")].iloc[0]

    memo = f"""# Jewish Share Final Methodological Assessment

## Research Question

The intended question was:

> Does the probability of being Jewish in an origin country at the time of Aliyah relate to the probability of later departure from Israel?

This memo assesses whether the current Jewish Share / Jewish Rarity feature can validly answer that question.

## 1. Can a True Historical Jewish-Share Feature Realistically Be Built?

In principle, a true feature would require a country-year panel with:

- country or historical entity
- year
- Jewish population
- total population
- consistent definitions across 1990-2022

The best Jewish-population source family is the American Jewish Year Book / Sergio DellaPergola World Jewish Population series, archived through the Berman Jewish DataBank. This source is academically credible and contains repeated country estimates, but it is not available locally as a clean structured country-year dataset covering every origin country from 1990-2022. Many years are available as reports/PDFs rather than a reproducible rectangular panel.

World Bank WDI provides strong annual total-population coverage for modern countries from 1960 onward, but it does not solve the Jewish-population numerator and does not fully solve historical entities such as USSR, Yugoslavia, Czechoslovakia, East Germany, and West Germany.

Conclusion: **a true historical Jewish-share feature may be possible only through a substantial archival extraction project from AJYB/Berman DataBank reports, plus careful definition harmonization. It is not realistically available as a clean reproducible feature with the current data.**

Source evidence:

- Berman Jewish DataBank indexes DellaPergola/AJYB World Jewish Population studies, including recent and historical reports: https://www.jewishdatabank.org/databank/search-results/?search=world+jewish+population+
- AJYB/DellaPergola reports describe the long-running world Jewish population estimate series and its publication history through AJYB/Berman DataBank.
- World Bank WDI total population is annual and broad, but it is only the denominator source: https://data.worldbank.org/indicator/SP.POP.TOTL

## 2. Current Feature Construction

| Construction type | Rows | Share |
|---|---:|---:|
| Exact same-year source alignment | {exact_rows:,} | {exact_pct:.2f}% |
| Historical country-year / historical-period match | {hist_rows:,} | {hist_pct:.2f}% |
| 2020 snapshot approximation | {snap_rows:,} | {snap_pct:.2f}% |
| Country + Aliyah-year for mostly 2020-2022 rows | {country_rows:,} | {country_pct:.2f}% |
| Modern-country approximation | {approx_rows:,} | {approx_pct:.4f}% |
| Missing | {missing_rows:,} | {missing_pct:.2f}% |

Major origins show the core problem:

{markdown_table(major)}

For the United States, France, Canada, and Argentina, most pre-2020 immigrants receive a **2020 Jewish-share value**. For USSR/Russia/Ukraine/Belarus, the feature is stronger historically, because the pipeline uses source-backed 1990 historical estimates for many rows.

## 3. What Does the Current Feature Measure?

The feature does **not** consistently measure:

> Jewish share at the time of Aliyah.

It more accurately measures:

> A hybrid of source-backed historical Jewish share for FSU-style cohorts and modern/current Jewish presence for many non-FSU countries.

Because 2020 snapshot values are assigned to many 1990-2019 immigrants from major Western and Latin American origins, the feature cannot be interpreted as a clean pre-Aliyah historical exposure.

## 4. Comparison With Jewish Community Size

Conceptually:

- Jewish Community Size measures **absolute community scale**.
- Jewish Share / Rarity measures **minority density or rarity**.

These are different concepts. A country can have a large Jewish community but a small Jewish share.

Statistically, however, the Jewish Share / Rarity feature has weak incremental value. The representation audit found:

- Log residents per Jew Pearson with departure: {rarity_best['pearson_with_departure']:.3f}
- Spearman with departure: {rarity_best['spearman_with_departure']:.3f}
- Partial correlation controlling for log GDP: {rarity_best['partial_corr_departure_control_log_gdp']:.3f}
- Partial correlation controlling for GDP, GDP-gap, passport strength, antisemitism, and Jewish community size: {rarity_best['partial_corr_departure_control_all_features']:.3f}
- Quintile rates: {rarity_best['quintile_rates']}

The relationship is weak and non-monotonic.

## 5. Unique Insight Beyond Existing Features

The feature is not simply GDP: Jewish share has weak direct correlation with GDP. But weak overlap does not automatically create thesis value. The tested rarity representations did not produce stable quintile or decile gradients, and the partial correlations after controls were small.

The observed patterns are better explained by origin-country composition than by a consistent rarity mechanism.

## 6. Decision

**C. Remove from Thesis.**

Rationale:

- Coverage is high, but temporal validity is not.
- Only {exact_pct:.2f}% of rows are exact same-year aligned.
- A large non-FSU share relies on 2020 cross-sectional proxies.
- Alternative rarity formulations do not produce a stable relationship.
- Incremental signal beyond GDP, GDP-gap, passport strength, antisemitism, and Jewish Community Size is weak.
- Interpretation would require caveats so extensive that the feature would distract from stronger, cleaner features.

## 7. Could Future Data Rescue It?

Yes, but only with a different data foundation:

1. Extract country-year Jewish population estimates from AJYB/DellaPergola/Berman DataBank reports across 1990-2022.
2. Harmonize definitions: core vs connected vs enlarged vs eligible Jewish population.
3. Resolve historical entities explicitly.
4. Pair each numerator with a same-year total population denominator from either the same report or a historically valid population source.
5. Re-run robustness tests and country-composition checks.

Until that exists, the current feature is not scientifically defensible as a thesis feature answering the original pre-Aliyah rarity question.
"""
    (DOCS / "jewish_share_final_methodological_assessment.md").write_text(memo)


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


def main() -> None:
    PROCESSED.mkdir(exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    temporal = make_temporal_summary()
    uniqueness = make_uniqueness()
    scorecard = make_scorecard()
    write_memo(temporal, uniqueness, scorecard)
    print("Created final Jewish Share methodological decision outputs.")
    print(scorecard.to_string(index=False))


if __name__ == "__main__":
    main()
