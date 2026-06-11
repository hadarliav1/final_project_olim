from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
OUT_PROCESSED = ROOT / "data" / "processed"
OUT_FIG = ROOT / "outputs" / "figures" / "pre_aliyah_jewish_community"
OUT_DOCS = ROOT / "docs"
FEATURE = ROOT / "data" / "features" / "jewish_community_pre_aliyah.csv"


ENGLISH_ORIGIN_LABELS = {
    'ארה"ב': "United States",
    'בריה"מ': "USSR",
    "רוסיה": "Russia",
    "צרפת": "France",
    "קנדה": "Canada",
    "אוקראינה": "Ukraine",
    "בריטניה": "United Kingdom",
    "ארגנטינה": "Argentina",
    "אוסטרליה": "Australia",
    "גרמניה": "Germany",
    "ברזיל": "Brazil",
    "בלארוס": "Belarus",
    "אוזבקיסטאן": "Uzbekistan",
    'דרא"פ': "South Africa",
    "מולדביה": "Moldova",
}


def metric(validation: pd.DataFrame, name: str) -> float:
    return float(validation.loc[validation["metric"].eq(name), "value"].iloc[0])


def plot(dep: pd.DataFrame) -> None:
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    order = [
        "Small Jewish communities",
        "Medium Jewish communities",
        "Large Jewish communities",
    ]
    dep = dep.set_index("community_size_group").loc[order].reset_index()
    colors = ["#9CB7C8", "#5F8FA8", "#1F5A7A"]
    overall = dep["leavers"].sum() / dep["sample_size"].sum() * 100

    fig, ax = plt.subplots(figsize=(10.5, 6.3))
    bars = ax.bar(order, dep["departure_rate_pct"], color=colors, width=0.58)
    ax.axhline(overall, color="#6B7280", linestyle=(0, (4, 4)), linewidth=1.2)
    ax.text(
        2.47,
        overall + 0.25,
        f"Overall: {overall:.1f}%",
        ha="right",
        va="bottom",
        fontsize=10,
        color="#4B5563",
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 2.5, "alpha": 0.9},
    )
    for bar, pct, n in zip(bars, dep["departure_rate_pct"], dep["sample_size"]):
        ax.text(bar.get_x() + bar.get_width() / 2, pct + 0.8, f"{pct:.1f}%", ha="center", va="bottom", fontsize=15, fontweight="bold", color="#111827")
        ax.text(bar.get_x() + bar.get_width() / 2, max(0.8, pct - 2.2), f"n={n:,.0f}", ha="center", va="top", fontsize=9, color="white", fontweight="bold")
    ax.set_title("Departure Rates by Origin-Country Jewish Community Size", loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.set_ylabel("Departure rate (%)", fontsize=12)
    ax.set_xlabel("")
    ax.set_ylim(0, max(dep["departure_rate_pct"].max() + 7, overall + 5))
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(["Small Jewish\ncommunities\n(<10k)", "Medium Jewish\ncommunities\n(10k-100k)", "Large Jewish\ncommunities\n(100k+)"], fontsize=10)
    ax.text(0, -0.19, "Community size uses core Jewish population estimates. Association only; not causal inference.", transform=ax.transAxes, fontsize=9, color="#4B5563")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(OUT_FIG / "jewish_community_final_visual_1.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    major = major_communities()
    major.to_csv(OUT_PROCESSED / "major_jewish_communities_departure_patterns.csv", index=False)

    plot_df = major.sort_values("jewish_population_size", ascending=True)
    fig, ax = plt.subplots(figsize=(10.8, 6.6))
    norm = plt.Normalize(plot_df["departure_rate_pct"].min(), plot_df["departure_rate_pct"].max())
    cmap = plt.cm.Blues
    bar_colors = [cmap(0.35 + 0.45 * norm(v)) for v in plot_df["departure_rate_pct"]]
    bars = ax.barh(plot_df["origin_country_en"], plot_df["jewish_population_size"], color=bar_colors, height=0.62)
    ax.set_xscale("log")
    ax.set_xlim(80_000, 8_500_000)
    ax.set_title("Major Jewish Communities and Departure Patterns", loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.set_xlabel("Core Jewish community size estimate (log scale)", fontsize=11)
    ax.set_ylabel("")
    ticks = [100_000, 250_000, 500_000, 1_000_000, 5_000_000]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["100k", "250k", "500k", "1M", "5M"], fontsize=9)
    for bar, (_, row) in zip(bars, plot_df.iterrows()):
        label_x = row["jewish_population_size"] * 1.08
        size_label = format_population(row["jewish_population_size"])
        ax.text(
            label_x,
            bar.get_y() + bar.get_height() / 2,
            f"{size_label} | {row['departure_rate_pct']:.1f}% departed | n={int(row['sample_size']):,}",
            va="center",
            ha="left",
            fontsize=9.2,
            color="#111827",
        )
    represented = major["sample_size"].sum()
    pct = represented / 1_628_784 * 100
    ax.text(
        0,
        -0.18,
        f"Selected by largest Jewish community estimates among origins with n>=1,000; excludes Israel. Selected origins represent {represented:,} immigrants ({pct:.1f}% of the dataset). Association only; not causal inference.",
        transform=ax.transAxes,
        fontsize=8.8,
        color="#4B5563",
    )
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(OUT_FIG / "jewish_community_final_visual_2.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def format_population(value: float) -> str:
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M".replace(".00M", "M")
    return f"{value / 1000:.0f}k"


def major_communities() -> pd.DataFrame:
    df = pd.read_csv(
        FEATURE,
        usecols=[
            "origin_country",
            "origin_country_iso3",
            "left_israel",
            "jewish_population_size",
            "missing_flag",
        ],
    )
    df = df[(~df["missing_flag"]) & (df["origin_country_iso3"] != "ISR")]
    grouped = (
        df.groupby(["origin_country", "origin_country_iso3"], dropna=False)
        .agg(
            sample_size=("left_israel", "size"),
            leavers=("left_israel", "sum"),
            departure_rate=("left_israel", "mean"),
            jewish_population_size=("jewish_population_size", "median"),
        )
        .reset_index()
    )
    selected = (
        grouped[grouped["sample_size"].ge(1000)]
        .sort_values(["jewish_population_size", "sample_size"], ascending=[False, False])
        .head(10)
        .copy()
    )
    selected["departure_rate_pct"] = selected["departure_rate"] * 100
    selected["origin_country_en"] = selected["origin_country"].map(ENGLISH_ORIGIN_LABELS).fillna(selected["origin_country"])
    selected["dataset_share_pct"] = selected["sample_size"] / 1_628_784 * 100
    return selected


def write_memos(validation: pd.DataFrame, overlap: pd.DataFrame, dep: pd.DataFrame) -> None:
    OUT_DOCS.mkdir(exist_ok=True)
    total = int(metric(validation, "total_rows"))
    covered = int(metric(validation, "covered_rows"))
    missing = int(metric(validation, "missing_rows"))
    direct = int(metric(validation, "direct_source_rows"))
    reconstructed = int(metric(validation, "reconstructed_rows"))
    approximated = int(metric(validation, "approximated_rows"))
    coverage = metric(validation, "coverage_pct")

    source_memo = f"""# Jewish Community Size Source Evaluation Memo

## Recommended Source Strategy

The strongest available strategy is to use the American Jewish Year Book / DellaPergola World Jewish Population series as the primary Jewish-population source.

For this build:

- The 2020 country panel comes from the local DellaPergola/AJYB-derived country table.
- Historical coverage for USSR, Soviet republics, Yugoslavia, Czechoslovakia, and East/West Germany is reconstructed from the 1990 Schmelz and DellaPergola AJYB report.
- World Bank total population is used only as supporting population-denominator context; the feature itself uses the Jewish-population source's own core population and pmp values when available.

## Source Evaluation

| Source | Coverage | Strengths | Weaknesses | Decision |
|---|---:|---|---|---|
| American Jewish Year Book / DellaPergola | Global country estimates; repeated historical reports | Academic demographic source; core/connected/enlarged definitions; suitable for country comparisons | Annual structured data are not locally available for all countries | Primary source |
| Berman Jewish DataBank | Public archive of AJYB reports | Strong historical credibility | Many reports are PDFs, limiting automated extraction | Historical reconstruction source |
| Pew Research | Strong modern survey method | Transparent for selected countries | Not a global historical country-year panel | Context only |
| Jewish Virtual Library / Wikipedia table | Accessible summary tables | Often derived from AJYB/DellaPergola | Secondary extract, not ideal as standalone source | Used only with explicit provenance |

## Feature Definition

Primary feature: **log-transformed core Jewish population size**, retaining raw size and Jewish-population share.

Absolute size is the clearest measure of community scale and potential diaspora network strength. The log transform is recommended for analysis because Jewish community size is extremely skewed. Population share is kept as context but is not the primary feature because small countries can produce high shares with small absolute communities.

## Historical Country Handling

USSR is not mapped to Russia. USSR-origin rows receive the source-backed 1990 USSR estimate. Soviet successor-state rows before 2020 receive source-backed 1990 republic estimates. Yugoslavia, Czechoslovakia, East Germany, and West Germany are handled as historical entities using direct 1990/1988 values. Successor-state territorial approximations are rare and explicitly flagged.

## Limitation

The feature is not a complete annual historical panel. Non-FSU rows before 2020 often use the 2020 country estimate as the nearest available source-backed country estimate, so those rows are contextual rather than strictly pre-Aliyah annual measures. This should be stated in the thesis if the feature is used.

## Source Links

- 2020 country panel provenance: https://en.wikipedia.org/wiki/Jewish_population_by_country
- 1990 historical AJYB report archived by Berman Jewish DataBank: https://www.jewishdatabank.org/content/upload/bjdb/1990_World_and_US_Jewish_Population_Analysis_%28Schmelz%2C_DellaPergola_1992%29.pdf
- World Bank total population metadata: https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SP.POP.TOTL
"""
    (OUT_DOCS / "source_evaluation_memo.md").write_text(source_memo)

    def corr(label: str) -> pd.Series:
        return overlap[
            (overlap["jewish_feature"] == "jewish_population_log")
            & (overlap["comparison_feature"] == label)
        ].iloc[0]

    corr_gdp = corr("GDP per capita PPP")
    corr_gap = corr("GDP-gap ratio")
    corr_anti = corr("Antisemitism Environment Index")
    corr_pass = corr("Passport Strength")
    max_dep = dep.loc[dep["departure_rate_pct"].idxmax()]
    min_dep = dep.loc[dep["departure_rate_pct"].idxmin()]
    spread = max_dep["departure_rate_pct"] - min_dep["departure_rate_pct"]

    recommendation = "Supplementary Context Feature"
    if coverage >= 95 and abs(corr_gdp["spearman"]) < 0.45 and spread >= 3:
        recommendation = "Core Feature"
    elif coverage < 70:
        recommendation = "Appendix Feature"

    assessment = f"""# Jewish Community Size Feature Assessment

## Validation

- Total rows: {total:,}
- Covered rows: {covered:,}
- Missing rows: {missing:,}
- Direct-source rows: {direct:,}
- Reconstructed/historical rows: {reconstructed:,}
- Approximated rows: {approximated:,}
- Coverage: {coverage:.2f}%
- Duplicate immigrant IDs: {int(metric(validation, 'duplicate_immigrant_ids')):,}
- Invalid population-size rows: {int(metric(validation, 'invalid_population_size_rows')):,}
- Invalid share rows: {int(metric(validation, 'invalid_share_rows')):,}

## Departure Pattern

| Group | Departure rate | n | Median GDP | Median antisemitism |
|---|---:|---:|---:|---:|
"""
    for _, row in dep.iterrows():
        assessment += (
            f"| {row['community_size_group']} | {row['departure_rate_pct']:.1f}% | "
            f"{int(row['sample_size']):,} | ${row['median_gdp']:,.0f} | "
            f"{row['median_antisemitism_score']:.1f} |\n"
        )

    assessment += f"""
The highest observed departure rate is in **{max_dep['community_size_group']}** at {max_dep['departure_rate_pct']:.1f}%. The lowest is in **{min_dep['community_size_group']}** at {min_dep['departure_rate_pct']:.1f}%, a spread of {spread:.1f} percentage points.

## Major Jewish-Origin Communities

The second visualization identifies the 10 represented origins with the largest Jewish community estimates among origins with at least 1,000 immigrants. These selected origins represent the bulk of the analyzed cohort and help explain which real-world communities drive the aggregate small/medium/large pattern. They are selected by community size, not by extreme departure rates.

## Overlap With Existing Features

Using log Jewish population size:

- GDP per capita PPP: Pearson {corr_gdp['pearson']:.3f}, Spearman {corr_gdp['spearman']:.3f}
- GDP-gap ratio: Pearson {corr_gap['pearson']:.3f}, Spearman {corr_gap['spearman']:.3f}
- Antisemitism Environment Index: Pearson {corr_anti['pearson']:.3f}, Spearman {corr_anti['spearman']:.3f}
- Passport Strength: Pearson {corr_pass['pearson']:.3f}, Spearman {corr_pass['spearman']:.3f}

The feature is not a close duplicate of GDP or passport strength. Its relationship with GDP-gap is moderate, likely because large historical Jewish communities in this cohort are concentrated in origin environments that differ economically from Israel.

## Interpretation

Jewish community size captures the scale of Jewish life in the origin country: community density, institutions, social networks, and potential alternative Jewish communal anchors outside Israel. It does not measure individual religiosity, Zionist ideology, household ties, or personal attachment to Israel.

The result is descriptive. Departure-rate differences across community-size groups may reflect country composition, migration period, selection into Aliyah, socioeconomic differences, or diaspora network effects. The feature should not be interpreted causally without additional modeling and sensitivity checks.

## Recommendation

**{recommendation}.**

The evidence supports inclusion as a meaningful feature, with a clear caveat about temporal measurement. Coverage is high ({coverage:.2f}%), historical entities are handled explicitly, and overlap with GDP is modest. The main risk is that non-FSU historical timing is approximated from a 2020 source panel.
"""
    (OUT_DOCS / "jewish_community_feature_assessment.md").write_text(assessment)


def main() -> None:
    validation = pd.read_csv(OUT_PROCESSED / "jewish_community_validation_report.csv")
    overlap = pd.read_csv(OUT_PROCESSED / "jewish_community_overlap_analysis.csv")
    dep = pd.read_csv(OUT_PROCESSED / "departure_by_jewish_community.csv")
    plot(dep)
    write_memos(validation, overlap, dep)
    print("Rendered Jewish community figures and memos.")


if __name__ == "__main__":
    main()
