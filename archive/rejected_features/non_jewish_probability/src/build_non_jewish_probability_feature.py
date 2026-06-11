from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCS = ROOT / "docs"
PROCESSED = DATA / "processed"
FEATURES = DATA / "features"
FIGS = ROOT / "outputs" / "figures" / "pre_aliyah_non_jewish_probability"

JEWISH = FEATURES / "jewish_community_pre_aliyah.csv"
OUT_FEATURE = FEATURES / "non_jewish_probability_pre_aliyah.csv"
GDP = FEATURES / "gdp_pre_aliyah_features_harmonized.csv"
GDP_GAP = FEATURES / "gdp_gap_features_harmonized.csv"
ANTISEMITISM = FEATURES / "antisemitism_pre_aliyah.csv"
PASSPORT_CURRENT = PROCESSED / "passport_strength_redundancy_analysis_sample.csv"
PASSPORT_RECOVERED = PROCESSED / "passport_strength_demig_recovered_rows.csv"


def build_feature() -> pd.DataFrame:
    df = pd.read_csv(JEWISH)
    jewish_share = df["jewish_population_share"].where(df["jewish_population_share"].between(0, 1))
    total_population = df["jewish_population_size"] / jewish_share
    out = pd.DataFrame(
        {
            "immigrant_id": df["immigrant_id"],
            "origin_country": df["origin_country"],
            "origin_country_iso3": df["origin_country_iso3"],
            "aliyah_year": df["aliyah_year"],
            "left_israel": df["left_israel"],
            "jewish_population": df["jewish_population_size"],
            "total_population": total_population,
            "jewish_share": jewish_share,
            "non_jewish_probability": 1 - jewish_share,
            "source_name": df["source_name"],
            "source_year_used": df["source_year_used"],
            "reconstruction_method": "derived_from_jewish_community_source_share",
            "historical_entity_flag": df["historical_entity_flag"],
            "approximation_flag": df["approximation_flag"],
            "missing_flag": df["missing_flag"] | jewish_share.isna() | total_population.isna(),
            "temporal_alignment_flag": df["temporal_alignment_flag"],
            "jewish_community_reconstruction_method": df["reconstruction_method"],
        }
    )
    out.loc[out["missing_flag"], ["total_population", "jewish_share", "non_jewish_probability"]] = np.nan
    return out


def validation(feature: pd.DataFrame) -> pd.DataFrame:
    total = len(feature)
    covered = int((~feature["missing_flag"]).sum())
    direct = int(
        feature["jewish_community_reconstruction_method"].isin(
            [
                "direct_country_2020_estimate",
                "historical_entity_direct",
                "historical_country_direct",
                "historical_entity_direct_affiliated",
                "historical_entity_direct_estimate",
                "historical_republic_direct",
            ]
        ).sum()
    )
    reconstructed = int(feature["jewish_community_reconstruction_method"].str.contains("historical", na=False).sum())
    approximated = int(feature["approximation_flag"].sum())
    invalid = int(
        feature["jewish_share"].dropna().lt(0).sum()
        + feature["jewish_share"].dropna().gt(1).sum()
        + feature["non_jewish_probability"].dropna().lt(0).sum()
        + feature["non_jewish_probability"].dropna().gt(1).sum()
    )
    rows = [
        ("overall", "total_rows", total),
        ("overall", "covered_rows", covered),
        ("overall", "missing_rows", total - covered),
        ("overall", "coverage_pct", covered / total * 100),
        ("overall", "direct_source_rows", direct),
        ("overall", "reconstructed_rows", reconstructed),
        ("overall", "approximated_rows", approximated),
        ("validation", "duplicate_immigrant_ids", total - feature["immigrant_id"].nunique()),
        ("validation", "invalid_probability_or_share_rows", invalid),
    ]
    for entity in ['בריה"מ', "יוגוסלביה", "צ'כוסלובקיה", "גרמניה המזרחית", "גרמניה המערבית"]:
        sub = feature[feature["origin_country"].eq(entity)]
        rows.extend(
            [
                (f"historical_entity:{entity}", "rows", len(sub)),
                (f"historical_entity:{entity}", "covered_rows", int((~sub["missing_flag"]).sum())),
                (f"historical_entity:{entity}", "missing_rows", int(sub["missing_flag"].sum())),
            ]
        )
    return pd.DataFrame(rows, columns=["section", "metric", "value"])


def load_passport_combined() -> pd.DataFrame:
    frames = []
    if PASSPORT_CURRENT.exists():
        frames.append(pd.read_csv(PASSPORT_CURRENT, usecols=["immigrant_id", "passport_strength_score"]))
    if PASSPORT_RECOVERED.exists():
        frames.append(pd.read_csv(PASSPORT_RECOVERED, usecols=["immigrant_id", "passport_strength_score"]))
    if not frames:
        return pd.DataFrame(columns=["immigrant_id", "passport_strength_score"])
    return pd.concat(frames, ignore_index=True).dropna().drop_duplicates("immigrant_id")


def overlap(feature: pd.DataFrame) -> pd.DataFrame:
    gdp = pd.read_csv(GDP, usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"])
    gap = pd.read_csv(GDP_GAP, usecols=["immigrant_id", "gdp_gap_ratio", "gdp_gap_absolute"])
    anti = pd.read_csv(ANTISEMITISM, usecols=["immigrant_id", "antisemitism_score"])
    passport = load_passport_combined()
    joined = (
        feature[["immigrant_id", "non_jewish_probability", "jewish_share", "jewish_population"]]
        .merge(gdp, on="immigrant_id", how="left")
        .merge(gap, on="immigrant_id", how="left")
        .merge(anti, on="immigrant_id", how="left")
        .merge(passport, on="immigrant_id", how="left")
    )
    pairs = [
        ("jewish_population", "Jewish Community Size"),
        ("final_origin_gdp_per_capita_ppp", "GDP per capita PPP"),
        ("gdp_gap_ratio", "GDP-gap ratio"),
        ("gdp_gap_absolute", "GDP-gap absolute"),
        ("antisemitism_score", "Antisemitism Environment Index"),
        ("passport_strength_score", "Passport Strength"),
    ]
    rows = []
    for col, label in pairs:
        sub = joined[["non_jewish_probability", col]].dropna()
        rows.append(
            {
                "feature": "non_jewish_probability",
                "comparison_feature": label,
                "n": len(sub),
                "pearson": sub["non_jewish_probability"].corr(sub[col], method="pearson") if len(sub) >= 3 else np.nan,
                "spearman": sub["non_jewish_probability"].corr(sub[col], method="spearman") if len(sub) >= 3 else np.nan,
            }
        )
    sub = joined[["non_jewish_probability", "jewish_share"]].dropna()
    rows.append(
        {
            "feature": "non_jewish_probability",
            "comparison_feature": "Jewish Share",
            "n": len(sub),
            "pearson": sub["non_jewish_probability"].corr(sub["jewish_share"], method="pearson"),
            "spearman": sub["non_jewish_probability"].corr(sub["jewish_share"], method="spearman"),
        }
    )
    return pd.DataFrame(rows)


def share_group(feature: pd.DataFrame) -> pd.Series:
    bins = [-np.inf, 0.0001, 0.001, 0.005, np.inf]
    labels = [
        "Very low Jewish share",
        "Low Jewish share",
        "Moderate Jewish share",
        "High Jewish share",
    ]
    return pd.cut(feature["jewish_share"], bins=bins, labels=labels, right=False)


def departure(feature: pd.DataFrame) -> pd.DataFrame:
    gdp = pd.read_csv(GDP, usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"])
    df = feature.merge(gdp, on="immigrant_id", how="left")
    df = df[~df["missing_flag"]].copy()
    df["jewish_share_group"] = share_group(df)
    order = [
        "Very low Jewish share",
        "Low Jewish share",
        "Moderate Jewish share",
        "High Jewish share",
    ]
    out = (
        df.groupby("jewish_share_group", observed=False)
        .agg(
            sample_size=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            departure_rate=("left_israel", "mean"),
            median_jewish_share=("jewish_share", "median"),
            median_non_jewish_probability=("non_jewish_probability", "median"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
        )
        .reindex(order)
        .reset_index()
    )
    out["departure_rate_pct"] = out["departure_rate"] * 100
    return out


def major_origins(feature: pd.DataFrame) -> pd.DataFrame:
    df = feature[~feature["missing_flag"]].copy()
    grouped = (
        df.groupby(["origin_country", "origin_country_iso3"], dropna=False)
        .agg(
            sample_size=("immigrant_id", "size"),
            departure_rate=("left_israel", "mean"),
            jewish_share=("jewish_share", "median"),
            non_jewish_probability=("non_jewish_probability", "median"),
        )
        .reset_index()
    )
    return grouped[grouped["sample_size"].ge(5000)].sort_values("jewish_share", ascending=False).head(12)


def plot(feature: pd.DataFrame, dep: pd.DataFrame) -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    colors = ["#B8C8D2", "#83A8BB", "#4F829C", "#1F5A7A"]
    overall = feature.loc[~feature["missing_flag"], "left_israel"].mean() * 100

    fig, ax = plt.subplots(figsize=(10.5, 6.3))
    x = dep["jewish_share_group"].astype(str).tolist()
    bars = ax.bar(x, dep["departure_rate_pct"], color=colors, width=0.62)
    ax.axhline(overall, color="#6B7280", linestyle=(0, (4, 4)), linewidth=1.2)
    ax.text(3.45, overall + 0.25, f"Overall: {overall:.1f}%", ha="right", va="bottom", fontsize=10, color="#4B5563", bbox={"facecolor": "white", "edgecolor": "none", "pad": 2.5, "alpha": 0.9})
    for bar, pct, n in zip(bars, dep["departure_rate_pct"], dep["sample_size"]):
        ax.text(bar.get_x() + bar.get_width()/2, pct + 0.75, f"{pct:.1f}%", ha="center", va="bottom", fontsize=14, fontweight="bold")
        ax.text(bar.get_x() + bar.get_width()/2, max(0.8, pct - 2.2), f"n={int(n):,}", ha="center", va="top", fontsize=8.8, color="white", fontweight="bold")
    ax.set_title("Departure Rates by Origin-Country Jewish Share Environment", loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.set_ylabel("Departure rate (%)")
    ax.set_xlabel("")
    ax.set_ylim(0, max(dep["departure_rate_pct"].max() + 6, overall + 5))
    ax.set_xticks(range(len(x)))
    ax.set_xticklabels(["Very low\n(<0.01%)", "Low\n(0.01%-0.1%)", "Moderate\n(0.1%-0.5%)", "High\n(0.5%+)"], fontsize=10)
    ax.text(0, -0.18, "Jewish share = Jewish population / total population. Association only; not causal inference.", transform=ax.transAxes, fontsize=9, color="#4B5563")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(FIGS / "non_jewish_probability_visual_1.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    m = major_origins(feature)
    m.to_csv(PROCESSED / "non_jewish_probability_major_origin_context.csv", index=False)
    labels = {
        'בריה"מ': "USSR", "רוסיה": "Russia", "אוקראינה": "Ukraine", 'ארה"ב': "United States",
        "צרפת": "France", "אתיופיה": "Ethiopia", "בלארוס": "Belarus", "אוזבקיסטאן": "Uzbekistan",
        "ארגנטינה": "Argentina", "בריטניה": "United Kingdom", "קזחסטאן": "Kazakhstan", "מולדביה": "Moldova",
        "אזרביג'אן": "Azerbaijan", "גאורגיה": "Georgia", "קנדה": "Canada", "ברזיל": "Brazil",
        'דרא"פ': "South Africa",
    }
    m["origin_label"] = m["origin_country"].map(labels).fillna(m["origin_country"])
    plot_df = m.sort_values("jewish_share", ascending=True)

    fig, ax = plt.subplots(figsize=(10.8, 6.6))
    bars = ax.barh(plot_df["origin_label"], plot_df["jewish_share"] * 100, color="#4F829C", height=0.62)
    for bar, (_, row) in zip(bars, plot_df.iterrows()):
        ax.text(
            row["jewish_share"] * 100 + 0.04,
            bar.get_y() + bar.get_height()/2,
            f"{row['jewish_share']*100:.2f}% Jewish | {row['departure_rate']*100:.1f}% departed | n={int(row['sample_size']):,}",
            ha="left",
            va="center",
            fontsize=9,
        )
    represented = int(m["sample_size"].sum())
    ax.set_title("Major Origins by Jewish Population Share", loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.set_xlabel("Jewish share of origin-country population (%)")
    ax.set_ylabel("")
    ax.set_xlim(0, max(plot_df["jewish_share"].max() * 100 + 0.8, 1.0))
    ax.text(0, -0.18, f"Context chart: highest Jewish-share major origins among origins with n>=5,000. Selected origins represent {represented:,} immigrants. Descriptive only.", transform=ax.transAxes, fontsize=9, color="#4B5563")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(FIGS / "non_jewish_probability_visual_2.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_docs(validation_df: pd.DataFrame, overlap_df: pd.DataFrame, dep: pd.DataFrame) -> None:
    DOCS.mkdir(exist_ok=True)
    def metric(name: str, section: str | None = None) -> float:
        subset = validation_df[validation_df["metric"].eq(name)]
        if section is not None:
            subset = subset[subset["section"].eq(section)]
        return float(subset["value"].iloc[0])
    source = """# Non-Jewish Probability Source Evaluation Memo

## Source Strategy

This feature is derived from the audited Jewish Community Size layer:

`non_jewish_probability = 1 - jewish_share`

The Jewish population numerator and Jewish population share come from the same source framework already used for the Jewish Community Size feature: American Jewish Year Book / DellaPergola World Jewish Population estimates, with 1990 Schmelz and DellaPergola historical estimates for USSR, Soviet republics, Yugoslavia, Czechoslovakia, and Germany-era entities.

For total population, the preferred denominator is the total population implied by the same source's Jews-per-million / share value:

`total_population = jewish_population / jewish_share`

This avoids mixing a Jewish-population estimate from one source year with a World Bank denominator from a different year. World Bank WDI remains the best general-purpose annual population source for modern sovereign states, but it does not solve historical-entity coverage for USSR/Yugoslavia/Czechoslovakia/East-West Germany without successor-state assumptions.

## Source Assessment

| Component | Preferred Source | Strength | Limitation |
|---|---|---|---|
| Jewish population | AJYB / DellaPergola World Jewish Population | Academic demographic estimates; historical reports | Not a fully structured annual country panel |
| Historical Jewish population | Berman Jewish DataBank archived AJYB reports | Source-backed historical entities | Requires report-specific extraction |
| Total population | Same-source implied denominator from pmp/share | Numerator-denominator consistency | Source year may not equal Aliyah year for all rows |
| Alternative total population | World Bank WDI population | Annual modern country panel | Weak historical entity support |

## Methodological Caveat

This feature is mechanically related to Jewish share and conceptually overlaps with Jewish Community Size. It should be assessed critically for redundancy before inclusion.
"""
    (DOCS / "source_evaluation_memo.md").write_text(source)

    def corr(label: str) -> pd.Series:
        return overlap_df[overlap_df["comparison_feature"].eq(label)].iloc[0]

    c_size = corr("Jewish Community Size")
    c_gdp = corr("GDP per capita PPP")
    c_gap = corr("GDP-gap ratio")
    c_anti = corr("Antisemitism Environment Index")
    c_pass = corr("Passport Strength")
    highest = dep.loc[dep["departure_rate_pct"].idxmax()]
    lowest = dep.loc[dep["departure_rate_pct"].idxmin()]
    spread = highest["departure_rate_pct"] - lowest["departure_rate_pct"]
    recommendation = "Supplementary Feature"
    if abs(c_size["spearman"]) > 0.8:
        recommendation = "Appendix Feature"
    if spread < 2:
        recommendation = "Remove"

    assessment = f"""# Non-Jewish Probability Feature Assessment

## Validation

- Total rows: {int(metric('total_rows', 'overall')):,}
- Covered rows: {int(metric('covered_rows', 'overall')):,}
- Missing rows: {int(metric('missing_rows', 'overall')):,}
- Coverage: {metric('coverage_pct', 'overall'):.2f}%
- Direct-source rows: {int(metric('direct_source_rows', 'overall')):,}
- Reconstructed rows: {int(metric('reconstructed_rows', 'overall')):,}
- Approximated rows: {int(metric('approximated_rows', 'overall')):,}
- Duplicate immigrant IDs: {int(metric('duplicate_immigrant_ids', 'validation')):,}
- Invalid probability/share rows: {int(metric('invalid_probability_or_share_rows', 'validation')):,}

## Departure Pattern

| Jewish-share environment | Departure rate | n | Median GDP |
|---|---:|---:|---:|
"""
    for _, row in dep.iterrows():
        assessment += f"| {row['jewish_share_group']} | {row['departure_rate_pct']:.1f}% | {int(row['sample_size']):,} | ${row['median_gdp']:,.0f} |\n"

    assessment += f"""
The highest observed departure rate is in **{highest['jewish_share_group']}** at {highest['departure_rate_pct']:.1f}%. The lowest is in **{lowest['jewish_share_group']}** at {lowest['departure_rate_pct']:.1f}%, a spread of {spread:.1f} percentage points.

## Overlap With Existing Features

- Jewish Community Size: Pearson {c_size['pearson']:.3f}, Spearman {c_size['spearman']:.3f}
- GDP per capita PPP: Pearson {c_gdp['pearson']:.3f}, Spearman {c_gdp['spearman']:.3f}
- GDP-gap ratio: Pearson {c_gap['pearson']:.3f}, Spearman {c_gap['spearman']:.3f}
- Antisemitism Environment Index: Pearson {c_anti['pearson']:.3f}, Spearman {c_anti['spearman']:.3f}
- Passport Strength: Pearson {c_pass['pearson']:.3f}, Spearman {c_pass['spearman']:.3f}

## Redundancy Assessment

Non-Jewish probability is not identical to Jewish Community Size: one measures population share, while the other measures absolute community scale. However, it is a deterministic transformation of Jewish share and therefore should not be presented as an independent construct from Jewish density.

It adds interpretability by translating Jewish share into an intuitive probability: the chance that a randomly selected person in the origin country was not Jewish. Its analytical value is strongest as a context or robustness companion to Jewish Community Size, not as a separate core explanatory feature.

## Recommendation

**{recommendation}.**

Use this feature only if the thesis needs an intuitive share/density framing. Otherwise, Jewish Community Size remains the cleaner primary feature. Do not include both as separate core features in the same model without careful multicollinearity handling.
"""
    (DOCS / "non_jewish_probability_feature_assessment.md").write_text(assessment)


def main() -> None:
    PROCESSED.mkdir(exist_ok=True)
    FEATURES.mkdir(exist_ok=True)
    feature = build_feature()
    feature.to_csv(OUT_FEATURE, index=False)
    val = validation(feature)
    val.to_csv(PROCESSED / "non_jewish_probability_validation_report.csv", index=False)
    over = overlap(feature)
    over.to_csv(PROCESSED / "non_jewish_probability_overlap_analysis.csv", index=False)
    dep = departure(feature)
    dep.to_csv(PROCESSED / "departure_by_jewish_share.csv", index=False)
    plot(feature, dep)
    write_docs(val, over, dep)
    print("Validation")
    print(val.to_string(index=False))
    print("\nOverlap")
    print(over.to_string(index=False))
    print("\nDeparture")
    print(dep.to_string(index=False))


if __name__ == "__main__":
    main()
