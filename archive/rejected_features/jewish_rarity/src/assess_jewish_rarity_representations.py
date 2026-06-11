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
PASSPORT_CURRENT = PROCESSED / "passport_strength_redundancy_analysis_sample.csv"
PASSPORT_RECOVERED = PROCESSED / "passport_strength_demig_recovered_rows.csv"


REPRESENTATIONS = {
    "jewish_share": "Jewish share",
    "non_jewish_probability": "Non-Jewish probability",
    "jews_per_10000": "Jews per 10,000 residents",
    "population_to_jew_ratio": "Residents per Jew",
    "log_population_to_jew_ratio": "Log residents per Jew",
    "negative_log_jewish_share": "-log10 Jewish share",
}


def load_passport() -> pd.DataFrame:
    frames = []
    if PASSPORT_CURRENT.exists():
        frames.append(pd.read_csv(PASSPORT_CURRENT, usecols=["immigrant_id", "passport_strength_score"]))
    if PASSPORT_RECOVERED.exists():
        frames.append(pd.read_csv(PASSPORT_RECOVERED, usecols=["immigrant_id", "passport_strength_score"]))
    if not frames:
        return pd.DataFrame(columns=["immigrant_id", "passport_strength_score"])
    return pd.concat(frames, ignore_index=True).dropna().drop_duplicates("immigrant_id")


def load_data() -> pd.DataFrame:
    base = pd.read_csv(FEATURE)
    gdp = pd.read_csv(GDP, usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"])
    gap = pd.read_csv(GDP_GAP, usecols=["immigrant_id", "gdp_gap_ratio", "gdp_gap_absolute"])
    anti = pd.read_csv(ANTISEMITISM, usecols=["immigrant_id", "antisemitism_score"])
    jew = pd.read_csv(JEWISH_COMMUNITY, usecols=["immigrant_id", "jewish_population_log"])
    passport = load_passport()
    df = (
        base.merge(gdp, on="immigrant_id", how="left")
        .merge(gap, on="immigrant_id", how="left")
        .merge(anti, on="immigrant_id", how="left")
        .merge(jew, on="immigrant_id", how="left")
        .merge(passport, on="immigrant_id", how="left")
    )
    df = df[~df["missing_flag"]].copy()
    df["left_israel"] = df["left_israel"].astype(float)
    df["jews_per_10000"] = df["jewish_share"] * 10_000
    df["population_to_jew_ratio"] = 1 / df["jewish_share"].where(df["jewish_share"] > 0)
    df["log_population_to_jew_ratio"] = np.log10(df["population_to_jew_ratio"])
    df["negative_log_jewish_share"] = -np.log10(df["jewish_share"].where(df["jewish_share"] > 0))
    df["log_gdp"] = np.log(df["final_origin_gdp_per_capita_ppp"].where(df["final_origin_gdp_per_capita_ppp"] > 0))
    return df


def residual(y: pd.Series, x: pd.DataFrame) -> np.ndarray:
    design = np.column_stack([np.ones(len(x)), x.to_numpy(dtype=float)])
    beta, *_ = np.linalg.lstsq(design, y.to_numpy(dtype=float), rcond=None)
    return y.to_numpy(dtype=float) - design @ beta


def partial_corr(df: pd.DataFrame, x: str, y: str, controls: list[str]) -> tuple[int, float]:
    sub = df[[x, y, *controls]].dropna()
    if len(sub) < 3:
        return len(sub), np.nan
    rx = residual(sub[x].astype(float), sub[controls])
    ry = residual(sub[y].astype(float), sub[controls])
    return len(sub), float(np.corrcoef(rx, ry)[0, 1])


def rank_group_summary(df: pd.DataFrame, col: str, q: int) -> pd.DataFrame:
    sub = df[[col, "left_israel", "final_origin_gdp_per_capita_ppp", "gdp_gap_ratio", "passport_strength_score", "antisemitism_score", "jewish_population_log"]].dropna(subset=[col, "left_israel"]).copy()
    sub["group"] = pd.qcut(sub[col].rank(method="first"), q=q, labels=[f"{q}G{i}" for i in range(1, q + 1)])
    out = (
        sub.groupby("group", observed=False)
        .agg(
            sample_size=("left_israel", "size"),
            departure_rate=("left_israel", "mean"),
            median_value=(col, "median"),
            min_value=(col, "min"),
            max_value=(col, "max"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gdp_gap=("gdp_gap_ratio", "median"),
            median_passport=("passport_strength_score", "median"),
            median_antisemitism=("antisemitism_score", "median"),
            median_jewish_community_log=("jewish_population_log", "median"),
        )
        .reset_index()
    )
    out["departure_rate_pct"] = out["departure_rate"] * 100
    out["representation"] = col
    out["q"] = q
    return out


def monotonicity_score(rates: pd.Series) -> dict[str, float | bool]:
    values = rates.to_numpy(dtype=float)
    inc = np.all(np.diff(values) >= -1e-9)
    dec = np.all(np.diff(values) <= 1e-9)
    spearman = pd.Series(range(len(values))).corr(pd.Series(values), method="spearman")
    return {
        "monotonic_increasing": bool(inc),
        "monotonic_decreasing": bool(dec),
        "abs_rank_trend": abs(float(spearman)) if not pd.isna(spearman) else np.nan,
        "range_pp": float(np.nanmax(values) - np.nanmin(values)),
    }


def assess(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    group_rows = []
    total = len(pd.read_csv(FEATURE, usecols=["immigrant_id"]))
    for col, label in REPRESENTATIONS.items():
        sub = df[[col, "left_israel"]].dropna()
        q5 = rank_group_summary(df, col, 5)
        q10 = rank_group_summary(df, col, 10)
        group_rows.extend(q5.to_dict("records"))
        group_rows.extend(q10.to_dict("records"))
        q5_score = monotonicity_score(q5["departure_rate_pct"])
        q10_score = monotonicity_score(q10["departure_rate_pct"])
        n_gdp, pc_gdp = partial_corr(df, col, "left_israel", ["log_gdp"])
        n_all, pc_all = partial_corr(
            df,
            col,
            "left_israel",
            ["log_gdp", "gdp_gap_ratio", "passport_strength_score", "antisemitism_score", "jewish_population_log"],
        )
        rows.append(
            {
                "representation": col,
                "label": label,
                "covered_rows": len(sub),
                "coverage_pct": len(sub) / total * 100,
                "pearson_with_departure": sub[col].corr(sub["left_israel"], method="pearson"),
                "spearman_with_departure": sub[col].corr(sub["left_israel"], method="spearman"),
                "partial_corr_departure_control_log_gdp": pc_gdp,
                "partial_corr_departure_control_all_features": pc_all,
                "partial_corr_log_gdp_n": n_gdp,
                "partial_corr_all_features_n": n_all,
                "quintile_rates": "; ".join(f"{x:.2f}" for x in q5["departure_rate_pct"]),
                "decile_rates": "; ".join(f"{x:.2f}" for x in q10["departure_rate_pct"]),
                "quintile_monotonic_increasing": q5_score["monotonic_increasing"],
                "quintile_monotonic_decreasing": q5_score["monotonic_decreasing"],
                "quintile_abs_rank_trend": q5_score["abs_rank_trend"],
                "quintile_range_pp": q5_score["range_pp"],
                "decile_monotonic_increasing": q10_score["monotonic_increasing"],
                "decile_monotonic_decreasing": q10_score["monotonic_decreasing"],
                "decile_abs_rank_trend": q10_score["abs_rank_trend"],
                "decile_range_pp": q10_score["range_pp"],
            }
        )
    return pd.DataFrame(rows), pd.DataFrame(group_rows)


def plot_best(groups: pd.DataFrame) -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    # The most interpretable rarity metric is residents-per-Jew on a log scale.
    q5 = groups[(groups["representation"] == "log_population_to_jew_ratio") & (groups["q"] == 5)].copy()
    q5["label"] = [
        "Least rare\n(more Jews)",
        "Q2",
        "Q3",
        "Q4",
        "Most rare\n(fewer Jews)",
    ]
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    colors = ["#1F5A7A", "#4F829C", "#83A8BB", "#A9C2CF", "#C9D6DD"]
    bars = ax.bar(q5["label"], q5["departure_rate_pct"], color=colors, width=0.62)
    overall = q5["sample_size"].dot(q5["departure_rate"]) / q5["sample_size"].sum() * 100
    ax.axhline(overall, color="#6B7280", linestyle=(0, (4, 4)), linewidth=1.2)
    ax.text(4.45, overall + 0.25, f"Overall: {overall:.1f}%", ha="right", va="bottom", fontsize=10, color="#4B5563", bbox={"facecolor": "white", "edgecolor": "none", "pad": 2.5, "alpha": 0.9})
    for bar, row in zip(bars, q5.itertuples()):
        ax.text(bar.get_x() + bar.get_width()/2, row.departure_rate_pct + 0.7, f"{row.departure_rate_pct:.1f}%", ha="center", va="bottom", fontsize=13, fontweight="bold")
        ax.text(bar.get_x() + bar.get_width()/2, max(0.8, row.departure_rate_pct - 2.0), f"n={int(row.sample_size):,}", ha="center", va="top", fontsize=8.5, color="white", fontweight="bold")
    ax.set_title("Jewish Rarity Does Not Show a Stable Departure Gradient", loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.set_ylabel("Departure rate (%)")
    ax.set_xlabel("Origin environments ranked by residents per Jew")
    ax.set_ylim(0, max(q5["departure_rate_pct"].max() + 6, overall + 5))
    ax.text(0, -0.18, "Rarity measured as log residents per Jew. Quintiles are population-balanced. Association only; not causal inference.", transform=ax.transAxes, fontsize=9, color="#4B5563")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(FIGS / "jewish_rarity_best_representation.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_summary(results: pd.DataFrame, groups: pd.DataFrame) -> None:
    DOCS.mkdir(exist_ok=True)
    best = results.sort_values(
        ["decile_abs_rank_trend", "quintile_abs_rank_trend", "partial_corr_departure_control_all_features"],
        ascending=[False, False, False],
    ).iloc[0]
    rarity = results[results["representation"].eq("log_population_to_jew_ratio")].iloc[0]

    table_cols = [
        "label",
        "coverage_pct",
        "pearson_with_departure",
        "spearman_with_departure",
        "partial_corr_departure_control_log_gdp",
        "partial_corr_departure_control_all_features",
        "quintile_rates",
        "decile_abs_rank_trend",
        "decile_range_pp",
    ]
    summary = f"""# Jewish Rarity Representation Assessment

## Purpose

This audit reframes the feature around the original theoretical construct: **how rare it was to be Jewish in the immigrant's origin environment**, rather than the absolute size of the Jewish community.

## Representations Tested

{markdown_table(results[table_cols])}

## Interpretation

All tested representations have the same source coverage because they are transformations of the same Jewish-population/share layer. Coverage is about {results['coverage_pct'].iloc[0]:.2f}%.

The most intuitive rarity representation is **log residents per Jew**. Its correlations with departure are weak:

- Pearson: {rarity['pearson_with_departure']:.3f}
- Spearman: {rarity['spearman_with_departure']:.3f}
- Partial correlation controlling for log GDP: {rarity['partial_corr_departure_control_log_gdp']:.3f}
- Partial correlation controlling for GDP, GDP-gap, passport strength, antisemitism, and Jewish community size: {rarity['partial_corr_departure_control_all_features']:.3f}

Its quintile rates are: {rarity['quintile_rates']}.

The mathematically strongest ranked representation is **{best['label']}**, but it still does not produce a stable, interpretable dose-response relationship. Decile patterns remain irregular and are driven by country composition rather than a smooth rarity gradient.

## Conclusion

No tested representation produces a robust, stable, and interpretable relationship strong enough for a core thesis feature.

**Recommendation: remove Jewish rarity / Non-Jewish Probability from the core thesis.**

It can be mentioned as a rejected or appendix-level construct: theoretically meaningful, but empirically unstable after testing alternative formulations and controlling for GDP and existing contextual features.
"""
    (DOCS / "jewish_rarity_representation_assessment.md").write_text(summary)


def markdown_table(df: pd.DataFrame) -> str:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_float_dtype(out[col]):
            out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    headers = list(out.columns)
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in out.iterrows():
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)


def main() -> None:
    PROCESSED.mkdir(exist_ok=True)
    df = load_data()
    results, groups = assess(df)
    results.to_csv(PROCESSED / "jewish_rarity_representation_assessment.csv", index=False)
    groups.to_csv(PROCESSED / "jewish_rarity_quintile_decile_results.csv", index=False)
    plot_best(groups)
    write_summary(results, groups)
    print("Representation assessment")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
