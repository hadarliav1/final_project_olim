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
FIGS = ROOT / "outputs" / "figures" / "pre_aliyah_democracy"

IMMIGRANTS = PROCESSED / "immigrants_clean_pre_2023.csv"
MAPPING = DATA / "mappings" / "origin_country_to_iso3.csv"
ELECTORAL = DATA / "external" / "democracy" / "electoral_democracy_index_owid.csv"
LIBERAL = DATA / "external" / "democracy" / "liberal_democracy_index_owid.csv"
OUT_FEATURE = FEATURES / "democracy_pre_aliyah.csv"

MASTER = PROCESSED / "master_pre_aliyah_feature_dataset.csv"


HISTORICAL_CODES = {
    "גרמניה המזרחית": "OWID_GDR",
    "גרמניה המערבית": "OWID_GFR",
    "ויטנאם הדרומית": "OWID_RVN",
}

UNSUPPORTED_HISTORICAL = {"בריה\"מ", "יוגוסלביה", "צ'כוסלובקיה"}


def load_panel() -> pd.DataFrame:
    electoral = pd.read_csv(ELECTORAL).rename(
        columns={
            "Code": "democracy_code",
            "Year": "source_year_used",
            "Electoral democracy index": "democracy_score",
            "Entity": "source_country_name",
        }
    )
    liberal = pd.read_csv(LIBERAL).rename(
        columns={
            "Code": "democracy_code",
            "Year": "source_year_used",
            "Liberal democracy index": "liberal_democracy_score",
        }
    )
    panel = electoral.merge(
        liberal[["democracy_code", "source_year_used", "liberal_democracy_score"]],
        on=["democracy_code", "source_year_used"],
        how="left",
    )
    return panel.dropna(subset=["democracy_code", "democracy_score"])[
        [
            "source_country_name",
            "democracy_code",
            "source_year_used",
            "democracy_score",
            "liberal_democracy_score",
        ]
    ]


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
    base = immigrants.merge(
        mapping,
        left_on="origin_country",
        right_on="origin_country_raw",
        how="left",
    ).drop(columns=["origin_country_raw"])
    base["democracy_code"] = base["origin_country_iso3"]
    base.loc[base["origin_country"].isin(HISTORICAL_CODES), "democracy_code"] = base.loc[
        base["origin_country"].isin(HISTORICAL_CODES), "origin_country"
    ].map(HISTORICAL_CODES)
    return base


def category(score: pd.Series) -> pd.Series:
    return pd.cut(
        score,
        bins=[-np.inf, 0.30, 0.60, np.inf],
        labels=["Low Democracy", "Medium Democracy", "High Democracy"],
        right=False,
    )


def reconstruction_method(row: pd.Series) -> str:
    if pd.isna(row["democracy_score"]):
        if row["origin_country"] in UNSUPPORTED_HISTORICAL:
            return "missing_unsupported_historical_entity"
        if row["origin_country"] in HISTORICAL_CODES:
            return "missing_historical_entity_no_country_year"
        return "missing_no_country_year_match"
    if row["origin_country"] in HISTORICAL_CODES:
        return "direct_historical_entity_country_year"
    if row["review_category"] == "historical_country":
        return "direct_historical_alias_country_year"
    return "direct_country_year_match"


def build_feature() -> pd.DataFrame:
    base = load_base()
    panel = load_panel()
    joined = base.merge(
        panel,
        left_on=["democracy_code", "aliyah_year"],
        right_on=["democracy_code", "source_year_used"],
        how="left",
    )
    joined["democracy_category"] = category(joined["democracy_score"]).astype("object")
    joined["source_name"] = "V-Dem Electoral Democracy Index via OWID Grapher"
    joined["reconstruction_method"] = joined.apply(reconstruction_method, axis=1)
    historical_names = set(HISTORICAL_CODES) | UNSUPPORTED_HISTORICAL
    joined["historical_entity_flag"] = joined["review_category"].eq("historical_country") | joined["origin_country"].isin(historical_names)
    joined["approximation_flag"] = False
    joined["missing_flag"] = joined["democracy_score"].isna()
    joined.loc[joined["missing_flag"], ["democracy_category", "source_name", "source_year_used"]] = [np.nan, "missing", np.nan]
    out = joined[
        [
            "immigrant_id",
            "origin_country",
            "origin_country_iso3",
            "aliyah_year",
            "left_israel",
            "democracy_score",
            "liberal_democracy_score",
            "democracy_category",
            "source_name",
            "source_year_used",
            "historical_entity_flag",
            "reconstruction_method",
            "approximation_flag",
            "missing_flag",
        ]
    ]
    return out


def validation(feature: pd.DataFrame) -> pd.DataFrame:
    total = len(feature)
    covered = int((~feature["missing_flag"]).sum())
    rows = [
        ("overall", "total_rows", total),
        ("overall", "covered_rows", covered),
        ("overall", "missing_rows", total - covered),
        ("overall", "coverage_pct", covered / total * 100),
        ("row_integrity", "unique_immigrant_ids", feature["immigrant_id"].nunique()),
        ("row_integrity", "duplicate_immigrant_ids", total - feature["immigrant_id"].nunique()),
        ("row_integrity", "invalid_democracy_score_rows", int(feature["democracy_score"].dropna().lt(0).sum() + feature["democracy_score"].dropna().gt(1).sum())),
        ("temporal_validity", "exact_country_year_matches", covered),
        ("temporal_validity", "historical_reconstructions", 0),
        ("temporal_validity", "approximations", int(feature["approximation_flag"].sum())),
        ("temporal_validity", "missing_rows", total - covered),
    ]
    for method, count in feature["reconstruction_method"].value_counts(dropna=False).items():
        rows.append(("method_breakdown", str(method), int(count)))
    for entity in ["בריה\"מ", "יוגוסלביה", "צ'כוסלובקיה", "גרמניה המזרחית", "גרמניה המערבית"]:
        sub = feature[feature["origin_country"].eq(entity)]
        rows.extend(
            [
                (f"historical_entity:{entity}", "rows", len(sub)),
                (f"historical_entity:{entity}", "covered_rows", int((~sub["missing_flag"]).sum())),
                (f"historical_entity:{entity}", "missing_rows", int(sub["missing_flag"].sum())),
            ]
        )
    out = pd.DataFrame(rows, columns=["section", "metric", "value"])
    out.to_csv(PROCESSED / "democracy_feature_validation_report.csv", index=False)
    return out


def overlap(feature: pd.DataFrame) -> pd.DataFrame:
    master = pd.read_csv(
        MASTER,
        usecols=[
            "immigrant_id",
            "gdp_origin_ppp",
            "gdp_gap_ratio",
            "jewish_population_log",
            "passport_strength_score",
            "antisemitism_score",
        ],
    )
    df = feature[["immigrant_id", "democracy_score"]].merge(master, on="immigrant_id", how="left")
    pairs = [
        ("gdp_origin_ppp", "GDP per capita PPP"),
        ("gdp_gap_ratio", "GDP Gap ratio"),
        ("jewish_population_log", "Jewish Community Size log"),
        ("passport_strength_score", "Passport Strength"),
        ("antisemitism_score", "Antisemitism Environment Index"),
    ]
    rows = []
    for col, label in pairs:
        sub = df[["democracy_score", col]].dropna()
        rows.append(
            {
                "comparison_feature": label,
                "n": len(sub),
                "pearson": sub["democracy_score"].corr(sub[col], method="pearson") if len(sub) >= 3 else np.nan,
                "spearman": sub["democracy_score"].corr(sub[col], method="spearman") if len(sub) >= 3 else np.nan,
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "democracy_overlap_analysis.csv", index=False)
    return out


def departure_analysis(feature: pd.DataFrame) -> pd.DataFrame:
    master = pd.read_csv(MASTER, usecols=["immigrant_id", "gdp_origin_ppp", "gdp_gap_ratio"])
    df = feature.merge(master, on="immigrant_id", how="left")
    df = df[~df["missing_flag"]].copy()
    order = ["Low Democracy", "Medium Democracy", "High Democracy"]
    out = (
        df.groupby("democracy_category", observed=False)
        .agg(
            sample_size=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            departure_rate=("left_israel", "mean"),
            median_democracy_score=("democracy_score", "median"),
            median_liberal_democracy_score=("liberal_democracy_score", "median"),
            median_gdp=("gdp_origin_ppp", "median"),
            median_gdp_gap=("gdp_gap_ratio", "median"),
        )
        .reindex(order)
        .reset_index()
    )
    out["departure_rate_pct"] = out["departure_rate"] * 100
    out.to_csv(PROCESSED / "democracy_departure_analysis.csv", index=False)
    return out


def robustness(feature: pd.DataFrame) -> pd.DataFrame:
    df = feature[~feature["missing_flag"]].copy()
    rows = []
    for q, name in [(3, "tercile"), (5, "quintile")]:
        df[f"{name}_group"] = pd.qcut(df["democracy_score"].rank(method="first"), q=q, labels=[f"{name}_{i}" for i in range(1, q + 1)])
        grp = (
            df.groupby(f"{name}_group", observed=False)
            .agg(
                sample_size=("immigrant_id", "size"),
                departure_rate=("left_israel", "mean"),
                median_democracy_score=("democracy_score", "median"),
            )
            .reset_index()
        )
        grp["departure_rate_pct"] = grp["departure_rate"] * 100
        rates = grp["departure_rate_pct"].to_numpy()
        monotonic = bool(np.all(np.diff(rates) >= 0) or np.all(np.diff(rates) <= 0))
        for _, row in grp.iterrows():
            rows.append(
                {
                    "grouping": name,
                    "group": row[f"{name}_group"],
                    "sample_size": int(row["sample_size"]),
                    "departure_rate_pct": row["departure_rate_pct"],
                    "median_democracy_score": row["median_democracy_score"],
                    "monotonic_grouping": monotonic,
                }
            )
    continuous = feature[["democracy_score", "left_israel"]].dropna()
    rows.append(
        {
            "grouping": "continuous",
            "group": "point_biserial_correlation",
            "sample_size": len(continuous),
            "departure_rate_pct": np.nan,
            "median_democracy_score": np.nan,
            "monotonic_grouping": np.nan,
            "pearson_with_departure": continuous["democracy_score"].corr(continuous["left_israel"].astype(float), method="pearson"),
            "spearman_with_departure": continuous["democracy_score"].corr(continuous["left_israel"].astype(float), method="spearman"),
        }
    )
    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "democracy_robustness_analysis.csv", index=False)
    return out


def plot_outputs(feature: pd.DataFrame, dep: pd.DataFrame) -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    colors = ["#9CB7C8", "#5F8FA8", "#1F5A7A"]
    overall = feature.loc[~feature["missing_flag"], "left_israel"].mean() * 100

    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    x = dep["democracy_category"].astype(str).tolist()
    bars = ax.bar(x, dep["departure_rate_pct"], color=colors, width=0.6)
    ax.axhline(overall, color="#6B7280", linestyle=(0, (4, 4)), linewidth=1.2)
    ax.text(1.52, overall + 0.35, f"Overall: {overall:.1f}%", ha="center", va="bottom", fontsize=10, color="#4B5563", bbox={"facecolor": "white", "edgecolor": "none", "pad": 2.5, "alpha": 0.9})
    for bar, row in zip(bars, dep.itertuples()):
        ax.text(bar.get_x() + bar.get_width()/2, row.departure_rate_pct + 0.7, f"{row.departure_rate_pct:.1f}%", ha="center", va="bottom", fontsize=14, fontweight="bold")
        ax.text(bar.get_x() + bar.get_width()/2, max(0.8, row.departure_rate_pct - 2.1), f"n={int(row.sample_size):,}", ha="center", va="top", fontsize=9, color="white", fontweight="bold")
    ax.set_title("Departure Rates by Origin-Country Democracy Level", loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.set_ylabel("Departure rate (%)")
    ax.set_xlabel("")
    ax.set_ylim(0, max(dep["departure_rate_pct"].max() + 6, overall + 5))
    ax.text(0, -0.18, "Democracy measured with V-Dem electoral democracy index in the immigrant's Aliyah year. Association only; not causal inference.", transform=ax.transAxes, fontsize=9, color="#4B5563")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(FIGS / "democracy_visual_1.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    gdp_k = dep["median_gdp"] / 1000
    bars = ax.bar(x, gdp_k, color=colors, width=0.6)
    for bar, value in zip(bars, gdp_k):
        ax.text(bar.get_x() + bar.get_width()/2, value + 0.7, f"${value:.1f}k", ha="center", va="bottom", fontsize=14, fontweight="bold")
    ax.set_title("Democracy Level Also Reflects Economic Context", loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.set_ylabel("Median origin GDP per capita PPP (thousands)")
    ax.set_xlabel("")
    ax.set_ylim(0, gdp_k.max() + 4)
    ax.text(0, -0.18, "Context chart: democracy is not identical to GDP, but higher-democracy groups are economically different.", transform=ax.transAxes, fontsize=9, color="#4B5563")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(FIGS / "democracy_visual_2.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_docs(validation_df: pd.DataFrame, overlap_df: pd.DataFrame, dep: pd.DataFrame, robust: pd.DataFrame) -> None:
    DOCS.mkdir(exist_ok=True)
    def metric(name: str, section: str | None = None) -> float:
        sub = validation_df[validation_df["metric"].eq(name)]
        if section is not None:
            sub = sub[sub["section"].eq(section)]
        return float(sub["value"].iloc[0])

    total = int(metric("total_rows", "overall"))
    covered = int(metric("covered_rows", "overall"))
    missing = int(metric("missing_rows", "overall"))
    coverage = float(metric("coverage_pct", "overall"))
    exact = int(metric("exact_country_year_matches", "temporal_validity"))
    approximations = int(metric("approximations", "temporal_validity"))

    source_eval = """# Democracy / Freedom Source Evaluation

## Recommendation

Primary source: **V-Dem Electoral Democracy Index**.

Primary feature: **Electoral Democracy Index**, scaled 0-1.

Secondary measure retained in the feature table: **Liberal Democracy Index**, also from V-Dem, for optional robustness/context.

## Implemented Panel

- Extract used: Our World in Data Grapher export of V-Dem electoral and liberal democracy indices.
- Available years in the extract: 1789-2025.
- Required project window: 1990-2022.
- Unit of observation: country/entity-year.
- Assignment rule: exact origin-country code + Aliyah year only.
- Modern snapshot proxies used: none.
- Statistical imputation used: none.
- Historical entities exposed directly in the public extract include East Germany and West Germany, but the immigrant rows for those entities did not align to available entity-years. USSR, Yugoslavia, and Czechoslovakia are not exposed as direct entities in this public OWID extract and were intentionally left missing rather than mapped to successor states.

## Source Comparison

| Source | Coverage | Historical-country support | Methodology | Reproducibility | Assessment |
|---|---|---|---|---|---|
| V-Dem | Country-year, long historical coverage; public data through 2025 in the OWID extract used here | Some historical entities present, including East/West Germany; USSR/Yugoslavia/Czechoslovakia not exposed as direct entities in the public OWID file | Expert-coded and measurement-model democracy indices | Public and reproducible | Best source |
| Freedom House | Since 1972; 195 countries and 13 territories in current report | Good modern country coverage; historical Excel archives exist | Political rights and civil liberties | Data access is public for academic use but less convenient for automated pipeline | Strong alternative, less ideal than V-Dem for this build |
| Polity IV/Polity5 | 1800-2018 major independent states | State-centered, not all territories; ends before 2022 | Authority characteristics / regime score | Public | Useful historical comparison, insufficient 2019-2022 coverage |
| Economist Democracy Index | Modern annual index, starts 2006 | Weak historical depth | Expert/index scoring | Not as open/historical | Not suitable for 1990-2022 historical feature |
| World Governance Indicators | 1996 onward, governance dimensions | Not a democracy index; modern states only | Governance perception/estimates | Public | Comparison only, not primary |

Source links:

- V-Dem dataset: https://www.v-dem.net/data/the-v-dem-dataset/
- OWID electoral democracy index CSV: https://ourworldindata.org/grapher/electoral-democracy-index
- Freedom House Freedom in the World: https://freedomhouse.org/report/freedom-world
- Polity Project: https://www.systemicpeace.org/polityproject.html
- Worldwide Governance Indicators: https://www.worldbank.org/en/publication/worldwide-governance-indicators

## Feature Definition

The primary measure is the V-Dem Electoral Democracy Index because it directly captures electoral competition, suffrage, clean elections, elected officials, and freedoms of association/expression around elections. It is more interpretable for the migration question than the full liberal democracy index, and it is more historically stable and open than the Economist index.
"""
    (DOCS / "democracy_source_evaluation.md").write_text(source_eval)

    corr_gdp = overlap_df[overlap_df["comparison_feature"].eq("GDP per capita PPP")].iloc[0]
    corr_gap = overlap_df[overlap_df["comparison_feature"].eq("GDP Gap ratio")].iloc[0]
    continuous = robust[robust["grouping"].eq("continuous")].iloc[0]
    terciles = robust[robust["grouping"].eq("tercile")]
    quintiles = robust[robust["grouping"].eq("quintile")]
    dep_spread = dep["departure_rate_pct"].max() - dep["departure_rate_pct"].min()

    recommendation = "Appendix Feature"
    if coverage >= 90 and dep_spread >= 3 and abs(corr_gdp["spearman"]) < 0.75:
        recommendation = "Supplementary Feature"
    if coverage < 75:
        recommendation = "Appendix Feature"
    if coverage < 60:
        recommendation = "Remove"

    assessment = f"""# Democracy Feature Assessment

## Validation

- Total rows: {total:,}
- Covered rows: {covered:,}
- Missing rows: {missing:,}
- Coverage: {coverage:.2f}%
- Exact origin-country + Aliyah-year matches: {exact:,}
- Approximations used: {approximations:,}

The feature is temporally clean for covered rows: all covered rows are exact country-year matches. The major weakness is missingness for unsupported historical entities, especially USSR, Yugoslavia, and Czechoslovakia in the public V-Dem/OWID file.

## Departure Analysis

| Democracy level | Departure rate | n | Median GDP | Median GDP Gap |
|---|---:|---:|---:|---:|
"""
    for _, row in dep.iterrows():
        assessment += f"| {row['democracy_category']} | {row['departure_rate_pct']:.1f}% | {int(row['sample_size']):,} | ${row['median_gdp']:,.0f} | {row['median_gdp_gap']:.3f} |\n"

    assessment += f"""
## Robustness

Tercile departure rates:

{markdown_table(terciles[['group','sample_size','departure_rate_pct','median_democracy_score','monotonic_grouping']])}

Quintile departure rates:

{markdown_table(quintiles[['group','sample_size','departure_rate_pct','median_democracy_score','monotonic_grouping']])}

Continuous democracy-score correlation with departure:

- Pearson: {continuous['pearson_with_departure']:.3f}
- Spearman: {continuous['spearman_with_departure']:.3f}

## Overlap With Existing Features

{markdown_table(overlap_df)}

Democracy overlaps with GDP and GDP Gap but is not identical. However, coverage loss due to historical entities is substantial and the relationship should be interpreted only among covered country-year rows.

## Recommendation

**{recommendation}.**

Rationale: the feature has strong temporal validity where covered, excellent source credibility, and no modern snapshot approximations. But missingness is too high for a core full-cohort feature because unsupported historical entities remove a large share of the 1990s/FSU immigration population. It is more defensible than Jewish Share temporally, but less complete than GDP/GDP Gap.
"""
    (DOCS / "democracy_feature_assessment.md").write_text(assessment)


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
    FEATURES.mkdir(exist_ok=True)
    PROCESSED.mkdir(exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    feature = build_feature()
    feature.to_csv(OUT_FEATURE, index=False)
    val = validation(feature)
    over = overlap(feature)
    dep = departure_analysis(feature)
    robust = robustness(feature)
    plot_outputs(feature, dep)
    write_docs(val, over, dep, robust)
    print("Validation")
    print(val.to_string(index=False))
    print("\nOverlap")
    print(over.to_string(index=False))
    print("\nDeparture")
    print(dep.to_string(index=False))
    print("\nRobustness")
    print(robust.to_string(index=False))


if __name__ == "__main__":
    main()
