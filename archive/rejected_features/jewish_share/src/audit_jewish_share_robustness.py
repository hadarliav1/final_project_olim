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
FEATURES = DATA / "features"
PROCESSED = DATA / "processed"
DOCS = ROOT / "docs"
FIGS = ROOT / "outputs" / "figures" / "pre_aliyah_non_jewish_probability"

FEATURE = FEATURES / "non_jewish_probability_pre_aliyah.csv"
GDP = FEATURES / "gdp_pre_aliyah_features_harmonized.csv"
GDP_GAP = FEATURES / "gdp_gap_features_harmonized.csv"
ANTISEMITISM = FEATURES / "antisemitism_pre_aliyah.csv"
JEWISH_COMMUNITY = FEATURES / "jewish_community_pre_aliyah.csv"


LABELS = {
    'ארה"ב': "United States",
    'בריה"מ': "USSR",
    "רוסיה": "Russia",
    "אוקראינה": "Ukraine",
    "צרפת": "France",
    "אתיופיה": "Ethiopia",
    "בלארוס": "Belarus",
    "אוזבקיסטאן": "Uzbekistan",
    "ארגנטינה": "Argentina",
    "בריטניה": "United Kingdom",
    "קזחסטאן": "Kazakhstan",
    "מולדביה": "Moldova",
    "אזרביג'אן": "Azerbaijan",
    "גאורגיה": "Georgia",
    "קנדה": "Canada",
    "ברזיל": "Brazil",
    'דרא"פ': "South Africa",
    "הודו": "India",
    "רומניה": "Romania",
    "אירן": "Iran",
    "בלגיה": "Belgium",
    "אוסטרליה": "Australia",
    "בולגריה": "Bulgaria",
    "גרמניה": "Germany",
    "לטביה": "Latvia",
    "הונגריה": "Hungary",
    "תורכיה": "Turkey",
    "מכסיקו": "Mexico",
    "איטליה": "Italy",
    "אורוגואי": "Uruguay",
}


def load_analysis() -> pd.DataFrame:
    base = pd.read_csv(FEATURE)
    gdp = pd.read_csv(GDP, usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"])
    gap = pd.read_csv(GDP_GAP, usecols=["immigrant_id", "gdp_gap_ratio", "gdp_gap_absolute"])
    anti = pd.read_csv(ANTISEMITISM, usecols=["immigrant_id", "antisemitism_score"])
    jew = pd.read_csv(JEWISH_COMMUNITY, usecols=["immigrant_id", "jewish_population_size", "jewish_population_log"])
    df = (
        base.merge(gdp, on="immigrant_id", how="left")
        .merge(gap, on="immigrant_id", how="left")
        .merge(anti, on="immigrant_id", how="left")
        .merge(jew, on="immigrant_id", how="left")
    )
    df = df[~df["missing_flag"]].copy()
    df["left_israel"] = df["left_israel"].astype(bool)
    return df


def assign_rank_groups(df: pd.DataFrame, q: int, prefix: str) -> pd.Series:
    # qcut struggles with tied country-level shares. Rank with first-tie handling to
    # make balanced row groups while retaining median share as interpretation.
    ranks = df["jewish_share"].rank(method="first")
    return pd.qcut(ranks, q=q, labels=[f"{prefix}{i}" for i in range(1, q + 1)])


def summarize_group(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    return (
        df.groupby(group_col, observed=False)
        .agg(
            sample_size=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            departure_rate=("left_israel", "mean"),
            median_jewish_share=("jewish_share", "median"),
            min_jewish_share=("jewish_share", "min"),
            max_jewish_share=("jewish_share", "max"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gdp_gap_ratio=("gdp_gap_ratio", "median"),
            median_antisemitism_score=("antisemitism_score", "median"),
        )
        .reset_index()
        .assign(departure_rate_pct=lambda x: x["departure_rate"] * 100)
    )


def current_group(df: pd.DataFrame) -> pd.Series:
    return pd.cut(
        df["jewish_share"],
        bins=[-np.inf, 0.0001, 0.001, 0.005, np.inf],
        labels=[
            "Very Low (<0.01%)",
            "Low (0.01%-0.1%)",
            "Moderate (0.1%-0.5%)",
            "High (0.5%+)",
        ],
        right=False,
    )


def composition(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["current_group"] = current_group(df)
    out = (
        df.groupby(["current_group", "origin_country", "origin_country_iso3"], observed=True, dropna=False)
        .agg(
            immigrant_count=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            departure_rate=("left_israel", "mean"),
            median_jewish_share=("jewish_share", "median"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gdp_gap_ratio=("gdp_gap_ratio", "median"),
            median_antisemitism_score=("antisemitism_score", "median"),
        )
        .reset_index()
    )
    out["departure_rate_pct"] = out["departure_rate"] * 100
    out = out[out["immigrant_count"].gt(0)].copy()
    out["origin_country_en"] = out["origin_country"].map(LABELS).fillna(out["origin_country"])
    out["rank_within_group"] = out.groupby("current_group", observed=False)["immigrant_count"].rank(method="first", ascending=False)
    return out[out["rank_within_group"].le(15)].sort_values(["current_group", "rank_within_group"])


def correlations(df: pd.DataFrame) -> pd.DataFrame:
    pairs = [
        ("jewish_population_log", "Jewish Community Size log"),
        ("final_origin_gdp_per_capita_ppp", "GDP per capita PPP"),
        ("gdp_gap_ratio", "GDP-gap ratio"),
        ("gdp_gap_absolute", "GDP-gap absolute"),
    ]
    rows = []
    x = "jewish_share"
    for col, label in pairs:
        sub = df[[x, col]].dropna()
        rows.append(
            {
                "comparison_feature": label,
                "n": len(sub),
                "pearson": sub[x].corr(sub[col], method="pearson"),
                "spearman": sub[x].corr(sub[col], method="spearman"),
                "partial_corr_controlling_log_gdp": np.nan,
            }
        )

    for col, label in [
        ("left_israel", "Departure outcome"),
        ("jewish_population_log", "Jewish Community Size log"),
        ("gdp_gap_ratio", "GDP-gap ratio"),
    ]:
        sub = df[[x, col, "final_origin_gdp_per_capita_ppp"]].dropna().copy()
        sub["log_gdp"] = np.log(sub["final_origin_gdp_per_capita_ppp"].where(sub["final_origin_gdp_per_capita_ppp"] > 0))
        sub = sub.dropna()
        px = residual(sub[x], sub[["log_gdp"]])
        py = residual(sub[col].astype(float), sub[["log_gdp"]])
        rows.append(
            {
                "comparison_feature": f"{label} | partial controlling log GDP",
                "n": len(sub),
                "pearson": sub[x].corr(sub[col].astype(float), method="pearson"),
                "spearman": sub[x].corr(sub[col].astype(float), method="spearman"),
                "partial_corr_controlling_log_gdp": np.corrcoef(px, py)[0, 1],
            }
        )
    return pd.DataFrame(rows)


def residual(y: pd.Series, x: pd.DataFrame) -> np.ndarray:
    design = np.column_stack([np.ones(len(x)), x.to_numpy(dtype=float)])
    beta, *_ = np.linalg.lstsq(design, y.to_numpy(dtype=float), rcond=None)
    return y.to_numpy(dtype=float) - design @ beta


def country_scatter(df: pd.DataFrame) -> pd.DataFrame:
    country = (
        df.groupby(["origin_country", "origin_country_iso3"], dropna=False)
        .agg(
            immigrant_count=("immigrant_id", "size"),
            departure_rate=("left_israel", "mean"),
            jewish_share=("jewish_share", "median"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
        )
        .reset_index()
    )
    country = country[country["immigrant_count"].ge(1000)].copy()
    country["origin_country_en"] = country["origin_country"].map(LABELS).fillna(country["origin_country"])
    country["departure_rate_pct"] = country["departure_rate"] * 100
    country["jewish_share_pct"] = country["jewish_share"] * 100
    country["gdp_group"] = pd.qcut(country["median_gdp"].rank(method="first"), 3, labels=["Lower GDP", "Middle GDP", "Higher GDP"])
    return country


def plot_replacement(country: pd.DataFrame) -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(11, 6.8))
    palette = {"Lower GDP": "#9CB7C8", "Middle GDP": "#5F8FA8", "Higher GDP": "#1F5A7A"}
    for group, sub in country.groupby("gdp_group", observed=False):
        ax.scatter(
            sub["jewish_share_pct"],
            sub["departure_rate_pct"],
            s=np.sqrt(sub["immigrant_count"]) * 12,
            alpha=0.72,
            label=str(group),
            color=palette[str(group)],
            edgecolor="white",
            linewidth=0.7,
        )
    label_candidates = country.sort_values("immigrant_count", ascending=False).head(12)
    for _, row in label_candidates.iterrows():
        ax.text(row["jewish_share_pct"] + 0.035, row["departure_rate_pct"] + 0.25, row["origin_country_en"], fontsize=8.5, color="#111827")
    ax.set_xscale("symlog", linthresh=0.02)
    ax.set_xlabel("Jewish share of origin-country population (%)")
    ax.set_ylabel("Departure rate (%)")
    ax.set_title("Country Composition Behind the Jewish-Share Pattern", loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.legend(title="Median GDP group", frameon=False, loc="upper right")
    ax.text(
        0,
        -0.18,
        "Each bubble is an origin country/entity with n>=1,000. Bubble size reflects immigrant count. Association only; not causal inference.",
        transform=ax.transAxes,
        fontsize=9,
        color="#4B5563",
    )
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(FIGS / "jewish_share_country_composition_scatter.png", dpi=220, bbox_inches="tight")
    # Replace current context chart per request if necessary.
    fig.savefig(FIGS / "non_jewish_probability_visual_2.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_summary(quint: pd.DataFrame, dec: pd.DataFrame, comp: pd.DataFrame, corr: pd.DataFrame, country: pd.DataFrame) -> None:
    DOCS.mkdir(exist_ok=True)
    very_low = comp[comp["current_group"].astype(str).eq("Very Low (<0.01%)")]
    low = comp[comp["current_group"].astype(str).eq("Low (0.01%-0.1%)")]
    top_vl = very_low.head(5)[["origin_country_en", "immigrant_count", "departure_rate_pct"]]
    top_low = low.head(5)[["origin_country_en", "immigrant_count", "departure_rate_pct"]]

    q_rates = quint["departure_rate_pct"].round(2).tolist()
    d_rates = dec["departure_rate_pct"].round(2).tolist()
    dep_partial = corr[corr["comparison_feature"].eq("Departure outcome | partial controlling log GDP")].iloc[0]
    size_partial = corr[corr["comparison_feature"].eq("Jewish Community Size log | partial controlling log GDP")].iloc[0]
    gdp_corr = corr[corr["comparison_feature"].eq("GDP per capita PPP")].iloc[0]
    size_corr = corr[corr["comparison_feature"].eq("Jewish Community Size log")].iloc[0]
    quint_md = markdown_table(quint[["jewish_share_quintile", "sample_size", "departure_rate_pct", "median_jewish_share", "median_gdp", "median_gdp_gap_ratio", "median_antisemitism_score"]])
    dec_md = markdown_table(dec[["jewish_share_decile", "sample_size", "departure_rate_pct", "median_jewish_share", "median_gdp", "median_gdp_gap_ratio", "median_antisemitism_score"]])
    top_vl_md = markdown_table(top_vl)
    top_low_md = markdown_table(top_low)
    corr_md = markdown_table(corr)

    summary = f"""# Jewish Share Robustness Audit

## Grouping Robustness

Population-balanced quintile departure rates:

{quint_md}

Population-balanced decile departure rates:

{dec_md}

The original threshold pattern is **not monotonic** and is sensitive to country composition. Quintiles produce departure rates {q_rates}; deciles produce {d_rates}. This indicates that the apparent Jewish-share relationship is not a smooth dose-response pattern.

## Composition: Very Low vs Low

Top drivers of the **Very Low** group:

{top_vl_md}

Top drivers of the **Low** group:

{top_low_md}

The Very Low group has a low departure rate primarily because it is dominated by Ethiopia and India-style low-GDP / distinct migration-context origins with very low departure rates. The Low group is much higher because it contains a different mix, including Brazil, South Africa, Romania, Bulgaria, Turkey, Mexico, Italy, Yugoslavia, Spain, and Poland-type contexts with substantially higher departure rates. The jump from 4.2% to 27.0% is therefore mostly a composition shift, not evidence that a slightly higher Jewish share mechanically increases departure.

## Feature Validity

Correlations:

{corr_md}

Jewish share is only weakly correlated with GDP per capita (Pearson {gdp_corr['pearson']:.3f}, Spearman {gdp_corr['spearman']:.3f}) and moderately related to Jewish Community Size (Pearson {size_corr['pearson']:.3f}, Spearman {size_corr['spearman']:.3f}). After controlling for log GDP, the partial correlation between Jewish share and departure is {dep_partial['partial_corr_controlling_log_gdp']:.3f}; the partial correlation with Jewish Community Size is {size_partial['partial_corr_controlling_log_gdp']:.3f}.

## Final Answer

The apparent relationship is best described as:

**Mostly explained by a few origin-country compositions, and not robust as a smooth independent relationship.**

It is not simply GDP composition, because Jewish share has weak direct correlation with GDP and the GDP-controlled association with departure remains nonzero. However, the balanced quintile/decile results and country scatter show that the pattern is driven by which countries fall into each Jewish-share band. This feature is useful as descriptive context, but it should not be presented as a core explanatory feature unless modeled with country/region controls and sensitivity checks.
"""
    (DOCS / "jewish_share_robustness_audit.md").write_text(summary)


def markdown_table(df: pd.DataFrame) -> str:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_float_dtype(out[col]):
            out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.4f}")
        elif pd.api.types.is_integer_dtype(out[col]):
            out[col] = out[col].map(lambda x: f"{x:,}")
    headers = list(out.columns)
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in out.iterrows():
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)


def main() -> None:
    PROCESSED.mkdir(exist_ok=True)
    df = load_analysis()
    df["jewish_share_quintile"] = assign_rank_groups(df, 5, "Q")
    df["jewish_share_decile"] = assign_rank_groups(df, 10, "D")
    quint = summarize_group(df, "jewish_share_quintile")
    dec = summarize_group(df, "jewish_share_decile")
    comp = composition(df)
    corr = correlations(df)
    country = country_scatter(df)

    quint.to_csv(PROCESSED / "jewish_share_quintile_robustness.csv", index=False)
    dec.to_csv(PROCESSED / "jewish_share_decile_robustness.csv", index=False)
    comp.to_csv(PROCESSED / "jewish_share_current_group_top_origins.csv", index=False)
    corr.to_csv(PROCESSED / "jewish_share_partial_correlations.csv", index=False)
    country.to_csv(PROCESSED / "jewish_share_country_scatter_data.csv", index=False)
    plot_replacement(country)
    write_summary(quint, dec, comp, corr, country)

    print("Quintiles")
    print(quint.to_string(index=False))
    print("\nDeciles")
    print(dec.to_string(index=False))
    print("\nCorrelations")
    print(corr.to_string(index=False))
    print("\nTop origins")
    print(comp.head(60).to_string(index=False))


if __name__ == "__main__":
    main()
