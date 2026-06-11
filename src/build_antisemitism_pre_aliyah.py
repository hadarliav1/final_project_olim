from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
IMMIGRANTS_PATH = ROOT / "data/processed/immigrants_clean_pre_2023.csv"
COUNTRY_MAP_PATH = ROOT / "data/mappings/origin_country_to_iso3.csv"
ADL_PATH = ROOT / "data/external/antisemitism/adl_global100_2014_country_scores.csv"
GDP_GAP_PATH = ROOT / "data/features/gdp_gap_features_harmonized.csv"
GDP_RAW_PATH = ROOT / "data/features/gdp_pre_aliyah_features_harmonized.csv"
PASSPORT_SAMPLE_PATH = ROOT / "data/processed/passport_strength_redundancy_analysis_sample.csv"

FEATURE_PATH = ROOT / "data/features/antisemitism_pre_aliyah.csv"
PROCESSED_DIR = ROOT / "data/processed"
FIG_DIR = ROOT / "outputs/figures/pre_aliyah_antisemitism"
DOC_PATH = ROOT / "docs/antisemitism_environment_index_summary.md"

OUTCOME_COL = "האם עזב?"
ALIYAH_COL = "שנת עליה"
ORIGIN_COL = "ארץ מוצא"

ADL_REGIONAL_AVERAGES = {
    "mena": 74.0,
    "eastern_europe": 34.0,
    "western_europe": 24.0,
    "sub_saharan_africa": 23.0,
    "asia": 22.0,
    "americas": 19.0,
    "oceania": 14.0,
}

ISO_REGION_FALLBACKS = {
    # MENA.
    "DZA": "mena",
    "BHR": "mena",
    "EGY": "mena",
    "IRN": "mena",
    "IRQ": "mena",
    "JOR": "mena",
    "KWT": "mena",
    "LBN": "mena",
    "LBY": "mena",
    "MAR": "mena",
    "OMN": "mena",
    "PSE": "mena",
    "QAT": "mena",
    "SAU": "mena",
    "SYR": "mena",
    "TUN": "mena",
    "TUR": "mena",
    "ARE": "mena",
    "YEM": "mena",
    # Eastern Europe and post-socialist Europe.
    "ALB": "eastern_europe",
    "ARM": "eastern_europe",
    "AZE": "eastern_europe",
    "BLR": "eastern_europe",
    "BIH": "eastern_europe",
    "BGR": "eastern_europe",
    "HRV": "eastern_europe",
    "CZE": "eastern_europe",
    "EST": "eastern_europe",
    "GEO": "eastern_europe",
    "HUN": "eastern_europe",
    "KAZ": "eastern_europe",
    "KGZ": "eastern_europe",
    "LVA": "eastern_europe",
    "LTU": "eastern_europe",
    "MDA": "eastern_europe",
    "MNE": "eastern_europe",
    "MKD": "eastern_europe",
    "POL": "eastern_europe",
    "ROU": "eastern_europe",
    "RUS": "eastern_europe",
    "SRB": "eastern_europe",
    "SVK": "eastern_europe",
    "SVN": "eastern_europe",
    "TJK": "eastern_europe",
    "TKM": "eastern_europe",
    "UKR": "eastern_europe",
    "UZB": "eastern_europe",
    # Western Europe.
    "AUT": "western_europe",
    "BEL": "western_europe",
    "CHE": "western_europe",
    "DEU": "western_europe",
    "DNK": "western_europe",
    "ESP": "western_europe",
    "FIN": "western_europe",
    "FRA": "western_europe",
    "GBR": "western_europe",
    "GRC": "western_europe",
    "IRL": "western_europe",
    "ISL": "western_europe",
    "ITA": "western_europe",
    "NLD": "western_europe",
    "NOR": "western_europe",
    "PRT": "western_europe",
    "SWE": "western_europe",
    # Sub-Saharan Africa.
    "AGO": "sub_saharan_africa",
    "BWA": "sub_saharan_africa",
    "CAF": "sub_saharan_africa",
    "CIV": "sub_saharan_africa",
    "CMR": "sub_saharan_africa",
    "COD": "sub_saharan_africa",
    "COG": "sub_saharan_africa",
    "ETH": "sub_saharan_africa",
    "GHA": "sub_saharan_africa",
    "KEN": "sub_saharan_africa",
    "MUS": "sub_saharan_africa",
    "NGA": "sub_saharan_africa",
    "SEN": "sub_saharan_africa",
    "TZA": "sub_saharan_africa",
    "UGA": "sub_saharan_africa",
    "ZAF": "sub_saharan_africa",
    # Asia.
    "AFG": "asia",
    "BGD": "asia",
    "CHN": "asia",
    "HKG": "asia",
    "IDN": "asia",
    "IND": "asia",
    "JPN": "asia",
    "KOR": "asia",
    "LAO": "asia",
    "MNG": "asia",
    "MYS": "asia",
    "NPL": "asia",
    "PHL": "asia",
    "SGP": "asia",
    "THA": "asia",
    "VNM": "asia",
    # Americas.
    "ARG": "americas",
    "BOL": "americas",
    "BRA": "americas",
    "CAN": "americas",
    "CHL": "americas",
    "COL": "americas",
    "CRI": "americas",
    "CUB": "americas",
    "ECU": "americas",
    "GLP": "americas",
    "GUF": "americas",
    "HND": "americas",
    "MTQ": "americas",
    "DOM": "americas",
    "DMA": "americas",
    "BRB": "americas",
    "BHS": "americas",
    "ATG": "americas",
    "GTM": "americas",
    "HTI": "americas",
    "JAM": "americas",
    "MEX": "americas",
    "NIC": "americas",
    "PAN": "americas",
    "PER": "americas",
    "PRY": "americas",
    "PRI": "americas",
    "CYM": "americas",
    "GRD": "americas",
    "SLV": "americas",
    "SUR": "americas",
    "TTO": "americas",
    "TCA": "americas",
    "URY": "americas",
    "USA": "americas",
    "VCT": "americas",
    "VEN": "americas",
    # Oceania.
    "AUS": "oceania",
    "FJI": "oceania",
    "FSM": "oceania",
    "MHL": "oceania",
    "NCL": "oceania",
    "NZL": "oceania",
    "PYF": "oceania",
    "SLB": "oceania",
    "VUT": "oceania",
    # Small European states and Mediterranean countries not individually covered by ADL.
    "AND": "western_europe",
    "CYP": "western_europe",
    "GIB": "western_europe",
    "LIE": "western_europe",
    "LUX": "western_europe",
    "MCO": "western_europe",
    "MLT": "western_europe",
    # Additional Africa/Asia countries absent from the ADL country table but covered by ADL regional averages.
    "BEN": "sub_saharan_africa",
    "ERI": "sub_saharan_africa",
    "GAB": "sub_saharan_africa",
    "GNB": "sub_saharan_africa",
    "LBR": "sub_saharan_africa",
    "MDG": "sub_saharan_africa",
    "MLI": "sub_saharan_africa",
    "MOZ": "sub_saharan_africa",
    "MWI": "sub_saharan_africa",
    "NAM": "sub_saharan_africa",
    "SLE": "sub_saharan_africa",
    "SDN": "sub_saharan_africa",
    "SYC": "sub_saharan_africa",
    "TGO": "sub_saharan_africa",
    "ZMB": "sub_saharan_africa",
    "ZWE": "sub_saharan_africa",
    "KHM": "asia",
    "LKA": "asia",
    "MAC": "asia",
    "MDV": "asia",
    "MMR": "asia",
    "PAK": "asia",
    "TWN": "asia",
}

HISTORICAL_ENTITY_RULES = {
    "בריה\"מ": "ussr_successor_weighted",
    "יוגוסלביה": "yugoslavia_successor_weighted",
    "צ'כוסלובקיה": "czechoslovakia_successor_weighted",
    "גרמניה המערבית": "germany_unified_proxy",
    "גרמניה המזרחית": "germany_unified_proxy",
    "ויטנאם הדרומית": "vietnam_unified_proxy",
    "קוריאה": "south_korea_proxy_for_unspecified_korea",
    "יהודה ושומרון": "west_bank_gaza_proxy",
}


def load_base() -> pd.DataFrame:
    immigrants = pd.read_csv(
        IMMIGRANTS_PATH,
        usecols=["immigrant_id", ALIYAH_COL, ORIGIN_COL, OUTCOME_COL],
        low_memory=False,
    ).rename(columns={ALIYAH_COL: "aliyah_year", ORIGIN_COL: "origin_country"})
    if immigrants["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id values found in immigrant table.")

    mapping = pd.read_csv(
        COUNTRY_MAP_PATH,
        usecols=["origin_country_raw", "origin_country_iso3", "review_category"],
        low_memory=False,
    ).rename(columns={"origin_country_raw": "origin_country"})
    mapping = mapping.drop_duplicates("origin_country")

    base = immigrants.merge(mapping, on="origin_country", how="left", validate="many_to_one")
    base["left_israel"] = pd.to_numeric(base[OUTCOME_COL], errors="coerce").eq(1)
    base["aliyah_year"] = pd.to_numeric(base["aliyah_year"], errors="coerce").astype("Int64")
    return base


def weighted_score(base: pd.DataFrame, adl: pd.DataFrame, iso_codes: list[str]) -> float:
    counts = base.loc[base["origin_country_iso3"].isin(iso_codes), "origin_country_iso3"].value_counts()
    scores = adl.set_index("iso3")["adl_global100_index_score"]
    usable = counts.index.intersection(scores.index)
    if len(usable) == 0:
        raise ValueError(f"No usable ADL successor scores for {iso_codes}")
    weights = counts.loc[usable]
    values = scores.loc[usable]
    return float(np.average(values, weights=weights))


def build_feature() -> pd.DataFrame:
    base = load_base()
    adl = pd.read_csv(ADL_PATH)
    if adl["iso3"].duplicated().any():
        raise ValueError("Duplicate ISO3 values found in ADL source table.")
    if not adl["adl_global100_index_score"].between(0, 100).all():
        raise ValueError("ADL source scores outside expected 0-100 range.")

    feature = base[
        ["immigrant_id", "origin_country", "origin_country_iso3", "aliyah_year", "left_israel"]
    ].copy()
    feature["antisemitism_score"] = np.nan
    feature["antisemitism_source"] = pd.NA
    feature["source_year_used"] = pd.NA
    feature["reconstruction_method"] = pd.NA
    feature["historical_entity_flag"] = feature["origin_country"].isin(HISTORICAL_ENTITY_RULES)
    feature["approximation_flag"] = False
    feature["missing_flag"] = True
    feature["temporal_alignment_flag"] = pd.NA

    score_map = adl.set_index("iso3")["adl_global100_index_score"].to_dict()
    direct = feature["origin_country_iso3"].isin(score_map)
    feature.loc[direct, "antisemitism_score"] = feature.loc[direct, "origin_country_iso3"].map(score_map)
    feature.loc[direct, "antisemitism_source"] = "ADL Global 100 2014"
    feature.loc[direct, "source_year_used"] = 2014
    feature.loc[direct, "reconstruction_method"] = "direct_country_score"
    feature.loc[direct, "missing_flag"] = False

    successor_scores = {
        "ussr_successor_weighted": weighted_score(
            base,
            adl,
            ["ARM", "AZE", "BLR", "EST", "GEO", "KAZ", "LVA", "LTU", "MDA", "RUS", "UKR"],
        ),
        "yugoslavia_successor_weighted": weighted_score(
            base, adl, ["BIH", "HRV", "MNE", "SRB", "SVN"]
        ),
        "czechoslovakia_successor_weighted": weighted_score(base, adl, ["CZE"]),
        "germany_unified_proxy": score_map["DEU"],
        "vietnam_unified_proxy": score_map["VNM"],
        "south_korea_proxy_for_unspecified_korea": score_map["KOR"],
        "west_bank_gaza_proxy": score_map["PSE"],
    }
    for origin, method in HISTORICAL_ENTITY_RULES.items():
        mask = feature["origin_country"].eq(origin) & feature["missing_flag"]
        if not mask.any():
            continue
        feature.loc[mask, "antisemitism_score"] = successor_scores[method]
        feature.loc[mask, "antisemitism_source"] = "ADL Global 100 2014"
        feature.loc[mask, "source_year_used"] = 2014
        feature.loc[mask, "reconstruction_method"] = method
        feature.loc[mask, "approximation_flag"] = True
        feature.loc[mask, "missing_flag"] = False

    unresolved_iso = feature["missing_flag"] & feature["origin_country_iso3"].notna()
    region_codes = feature.loc[unresolved_iso, "origin_country_iso3"].map(ISO_REGION_FALLBACKS)
    region_mask = unresolved_iso & region_codes.notna()
    feature.loc[region_mask, "antisemitism_score"] = region_codes.loc[region_mask].map(
        ADL_REGIONAL_AVERAGES
    )
    feature.loc[region_mask, "antisemitism_source"] = "ADL Global 100 2014 regional average"
    feature.loc[region_mask, "source_year_used"] = 2014
    feature.loc[region_mask, "reconstruction_method"] = (
        "adl_published_regional_average_" + region_codes.loc[region_mask].astype(str)
    )
    feature.loc[region_mask, "approximation_flag"] = True
    feature.loc[region_mask, "missing_flag"] = False

    feature["temporal_alignment_flag"] = np.where(
        feature["source_year_used"].isna(),
        "missing",
        np.where(
            feature["aliyah_year"].le(2014),
            "nearest_available_source_after_or_during_aliyah",
            "nearest_available_source_before_aliyah",
        ),
    )

    if feature["immigrant_id"].duplicated().any():
        raise ValueError("Feature output contains duplicate immigrant_id values.")
    return feature


def add_antisemitism_level(feature: pd.DataFrame) -> pd.DataFrame:
    df = feature.copy()
    conditions = [
        df["antisemitism_score"].lt(20),
        df["antisemitism_score"].ge(20) & df["antisemitism_score"].lt(35),
        df["antisemitism_score"].ge(35),
    ]
    labels = ["Lower antisemitic-attitude environment", "Moderate environment", "Higher environment"]
    df["antisemitism_level"] = np.select(conditions, labels, default=pd.NA)
    df["antisemitism_level"] = pd.Categorical(df["antisemitism_level"], labels, ordered=True)
    return df


def summarize(feature: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    valid = feature.loc[~feature["missing_flag"]].copy()
    coverage = (
        feature.groupby(["reconstruction_method", "missing_flag", "approximation_flag"], dropna=False)
        .agg(rows=("immigrant_id", "size"), leavers=("left_israel", "sum"))
        .reset_index()
    )
    coverage["share_of_all_rows"] = coverage["rows"] / len(feature)
    coverage["departure_rate"] = coverage["leavers"] / coverage["rows"]

    country = (
        feature.groupby(["origin_country", "origin_country_iso3", "reconstruction_method"], dropna=False)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            antisemitism_score=("antisemitism_score", "first"),
            missing_rows=("missing_flag", "sum"),
        )
        .reset_index()
    )
    country["departure_rate"] = country["leavers"] / country["rows"]
    country = country.sort_values("rows", ascending=False)

    levels = add_antisemitism_level(valid)
    level_summary = (
        levels.groupby("antisemitism_level", observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            median_score=("antisemitism_score", "median"),
            min_score=("antisemitism_score", "min"),
            max_score=("antisemitism_score", "max"),
        )
        .reset_index()
    )
    level_summary["departure_rate"] = level_summary["leavers"] / level_summary["rows"]
    return coverage, country, level_summary


def correlation_outputs(feature: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    gdp_gap = pd.read_csv(
        GDP_GAP_PATH,
        usecols=["immigrant_id", "gdp_gap_ratio", "gdp_gap_absolute"],
        low_memory=False,
    )
    gdp_raw = pd.read_csv(
        GDP_RAW_PATH,
        usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"],
        low_memory=False,
    )
    merged = feature.loc[~feature["missing_flag"], ["immigrant_id", "antisemitism_score"]].merge(
        gdp_raw, on="immigrant_id", how="left", validate="one_to_one"
    )
    merged = merged.merge(gdp_gap, on="immigrant_id", how="left", validate="one_to_one")

    rows = []
    for col in ["final_origin_gdp_per_capita_ppp", "gdp_gap_ratio", "gdp_gap_absolute"]:
        sub = merged[["antisemitism_score", col]].dropna()
        rows.append(
            {
                "comparison": f"antisemitism_score_vs_{col}",
                "rows": len(sub),
                "pearson": sub["antisemitism_score"].corr(sub[col], method="pearson"),
                "spearman": sub["antisemitism_score"].corr(sub[col], method="spearman"),
            }
        )

    passport_rows = []
    if PASSPORT_SAMPLE_PATH.exists():
        passport = pd.read_csv(
            PASSPORT_SAMPLE_PATH,
            usecols=["immigrant_id", "passport_strength_score"],
            low_memory=False,
        )
        pmerged = feature.loc[
            ~feature["missing_flag"], ["immigrant_id", "antisemitism_score"]
        ].merge(passport, on="immigrant_id", how="inner", validate="one_to_one")
        psub = pmerged.dropna()
        rows.append(
            {
                "comparison": "antisemitism_score_vs_passport_strength_score",
                "rows": len(psub),
                "pearson": psub["antisemitism_score"].corr(
                    psub["passport_strength_score"], method="pearson"
                ),
                "spearman": psub["antisemitism_score"].corr(
                    psub["passport_strength_score"], method="spearman"
                ),
            }
        )

    direct = feature.loc[
        feature["reconstruction_method"].eq("direct_country_score"),
        ["origin_country", "origin_country_iso3", "antisemitism_score"],
    ].drop_duplicates()
    gcountry = (
        merged.merge(
            feature[["immigrant_id", "origin_country", "origin_country_iso3"]],
            on="immigrant_id",
            how="left",
        )
        .groupby(["origin_country", "origin_country_iso3"], dropna=False)
        .agg(
            rows=("immigrant_id", "size"),
            antisemitism_score=("antisemitism_score", "first"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gap_ratio=("gdp_gap_ratio", "median"),
        )
        .reset_index()
    )
    gcountry = gcountry.loc[gcountry["rows"].ge(250)].copy()
    gcountry["gdp_pctile"] = gcountry["median_gdp"].rank(pct=True)
    gcountry["antisemitism_pctile"] = gcountry["antisemitism_score"].rank(pct=True)
    gcountry["divergence_type"] = np.select(
        [
            gcountry["gdp_pctile"].ge(0.70) & gcountry["antisemitism_pctile"].ge(0.70),
            gcountry["gdp_pctile"].le(0.30) & gcountry["antisemitism_pctile"].le(0.30),
            gcountry["gdp_pctile"].ge(0.70) & gcountry["antisemitism_pctile"].le(0.30),
            gcountry["gdp_pctile"].le(0.30) & gcountry["antisemitism_pctile"].ge(0.70),
        ],
        [
            "high_gdp_high_antisemitism",
            "low_gdp_low_antisemitism",
            "high_gdp_low_antisemitism",
            "low_gdp_high_antisemitism",
        ],
        default="middle_or_mixed",
    )
    return pd.DataFrame(rows), gcountry.sort_values(["divergence_type", "rows"], ascending=[True, False])


def save_chart(level_summary: pd.DataFrame) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    order = [
        "Lower antisemitic-attitude environment",
        "Moderate environment",
        "Higher environment",
    ]
    stats = level_summary.set_index("antisemitism_level").reindex(order).reset_index()
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    colors = ["#7398B8", "#C5A267", "#9C4E44"]
    x = np.arange(len(stats))
    ax.bar(x, stats["departure_rate"], color=colors, width=0.62)
    overall = stats["leavers"].sum() / stats["rows"].sum()
    ax.axhline(overall, color="#666666", linewidth=1.1, linestyle=(0, (4, 4)))
    ax.text(
        len(stats) - 0.05,
        overall + 0.004,
        f"Overall: {overall:.0%}",
        ha="right",
        va="bottom",
        fontsize=10,
        color="#555555",
    )
    labels = [
        "Lower\n(<20%)",
        "Moderate\n(20%-34%)",
        "Higher\n(35%+)",
    ]
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Departure rate")
    ax.set_xlabel("Origin-country antisemitic-attitude environment")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color="#E5E5E5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title(
        "Departure Rates by Origin-Country Antisemitism Environment",
        loc="left",
        pad=28,
        fontsize=16,
        fontweight="bold",
    )
    ax.text(
        0,
        1.035,
        "ADL Global 100 score: share of adults endorsing at least 6 of 11 antisemitic stereotypes.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10.5,
        color="#555555",
    )
    ymax = max(0.25, stats["departure_rate"].max() + 0.06)
    ax.set_ylim(0, ymax)
    for idx, row in stats.iterrows():
        ax.text(
            idx,
            row["departure_rate"] + 0.008,
            f"{row['departure_rate']:.1%}",
            ha="center",
            va="bottom",
            fontsize=15,
            fontweight="bold",
            color="#303030",
        )
        ax.text(
            idx,
            row["departure_rate"] + 0.034,
            f"n={int(row['rows']):,}",
            ha="center",
            va="bottom",
            fontsize=9,
            color="#666666",
        )
    ax.text(
        0.99,
        -0.18,
        "Association only; not causal inference.",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9.5,
        color="#666666",
    )
    fig.tight_layout(rect=[0.02, 0.06, 0.98, 0.94])
    out = FIG_DIR / "departure_rate_by_antisemitism_level.png"
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def simple_markdown_table(df: pd.DataFrame, floatfmt: str = ".3f") -> str:
    if df.empty:
        return "_No rows._"
    display = df.copy()
    for col in display.columns:
        if pd.api.types.is_float_dtype(display[col]):
            display[col] = display[col].map(lambda value: "" if pd.isna(value) else format(value, floatfmt))
        else:
            display[col] = display[col].map(lambda value: "" if pd.isna(value) else str(value))
    header = "| " + " | ".join(display.columns) + " |"
    sep = "| " + " | ".join(["---"] * len(display.columns)) + " |"
    rows = ["| " + " | ".join(row) + " |" for row in display.astype(str).to_numpy()]
    return "\n".join([header, sep, *rows])


def write_summary(
    feature: pd.DataFrame,
    coverage: pd.DataFrame,
    country: pd.DataFrame,
    levels: pd.DataFrame,
    correlations: pd.DataFrame,
    divergences: pd.DataFrame,
    chart_path: Path,
) -> None:
    total = len(feature)
    covered = int((~feature["missing_flag"]).sum())
    direct = int(feature["reconstruction_method"].eq("direct_country_score").sum())
    approx = int(feature["approximation_flag"].sum())
    missing = int(feature["missing_flag"].sum())
    departure_overall = feature["left_israel"].mean()
    valid_departure = feature.loc[~feature["missing_flag"], "left_israel"].mean()
    top_missing = country.loc[country["missing_rows"].gt(0)].head(10)

    corr_md = simple_markdown_table(correlations)
    levels_md = simple_markdown_table(levels)
    coverage_md = simple_markdown_table(coverage.sort_values("rows", ascending=False))
    div_md = simple_markdown_table(divergences.loc[divergences["divergence_type"].ne("middle_or_mixed")].head(15))
    missing_md = simple_markdown_table(top_missing)

    DOC_PATH.write_text(
        f"""# Antisemitism Environment Index Summary

## Source Evaluation

Primary source used: ADL Global 100 2014. The source measures antisemitic attitudes, not antisemitic incidents. Its score is the percentage of adults in a country or territory who answered at least 6 of 11 antisemitic stereotype statements as probably true. Fieldwork was conducted from July 2013 to February 2014.

Other sources were evaluated but not used as the primary production source:

- FRA surveys: strong for Jewish experiences and perceived insecurity, but limited mainly to EU countries and not suitable for global origin-country coverage.
- Pew and World Values Survey: academically credible and sometimes historical, but country coverage and Jewish-specific question availability are uneven.
- Hate-crime and incident datasets: behaviorally relevant, but reporting systems differ sharply across countries, creating severe comparability bias.
- ADL A.T.L.A.S. and current ADL Global 100 dashboards: conceptually relevant, but current country tables are distributed through interactive/request-data flows rather than a simple reproducible CSV in this project.

## Feature Definition

The feature captures origin-country antisemitic-attitude environment: broad social acceptance of negative Jewish stereotypes. It does not directly measure physical danger, state policy, Jewish community experience, or individual immigrant exposure.

## Historical Feasibility

Historical entities are not silently mapped to a single successor country. They are flagged:

- USSR: cohort-weighted successor-state approximation using ADL-covered post-Soviet successor states observed in the immigrant data.
- Yugoslavia: cohort-weighted successor-state approximation using ADL-covered successor states.
- Czechoslovakia: successor approximation based on available Czech score; Slovakia is not directly covered in the ADL table.
- East/West Germany: unified Germany proxy.

These are contextual approximations, not reconstructed historical survey observations.

## Coverage Audit

- Total immigrant rows: {total:,}
- Covered rows: {covered:,} ({covered / total:.2%})
- Direct ADL country-score rows: {direct:,} ({direct / total:.2%})
- Approximated rows: {approx:,} ({approx / total:.2%})
- Remaining missing rows: {missing:,} ({missing / total:.2%})
- Overall departure rate in full population: {departure_overall:.2%}
- Departure rate among covered rows: {valid_departure:.2%}

### Coverage by Method

{coverage_md}

### Remaining Missing Origins

{missing_md}

## Relationship to GDP and Passport Features

{corr_md}

The antisemitism score is conceptually distinct from GDP and passport strength, but it is not completely independent. Some overlap is expected because country institutions, political culture, income level, and international integration are intertwined. The feature should therefore be interpreted as a social/political context variable rather than as a clean causal exposure.

### Divergent Country Cases

{div_md}

## Outcome Pattern

{levels_md}

The descriptive chart is saved to `{chart_path.relative_to(ROOT)}`.

## Interpretation

This feature adds a push-factor dimension that GDP does not capture: social hostility toward Jews in the origin environment. Higher antisemitic-attitude scores may represent stronger Jewish-security motivations for Aliyah and potentially different expectations about staying in Israel. At the same time, the descriptive association cannot distinguish antisemitism exposure from confounders such as region, migration wave, age composition, family networks, economic opportunity, or passport mobility.

## Academic Caution

This feature is usable as a transparent contextual feature, but it should be described carefully in the thesis. For pre-2014 Aliyah cohorts, the ADL measure is a nearest-available country-context proxy, not a contemporaneous pre-Aliyah measurement. The feature is strongest for descriptive comparisons and robustness/supplementary analysis; causal claims are not warranted.
""",
        encoding="utf-8",
    )


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    feature = build_feature()
    feature.to_csv(FEATURE_PATH, index=False)

    coverage, country, levels = summarize(feature)
    correlations, divergences = correlation_outputs(feature)

    coverage.to_csv(PROCESSED_DIR / "antisemitism_coverage_by_method.csv", index=False)
    country.to_csv(PROCESSED_DIR / "antisemitism_country_coverage_audit.csv", index=False)
    levels.to_csv(PROCESSED_DIR / "antisemitism_departure_by_level.csv", index=False)
    correlations.to_csv(PROCESSED_DIR / "antisemitism_overlap_correlations.csv", index=False)
    divergences.to_csv(PROCESSED_DIR / "antisemitism_gdp_divergent_country_cases.csv", index=False)

    validation = pd.DataFrame(
        [
            {"metric": "total_rows", "value": len(feature)},
            {"metric": "duplicate_immigrant_ids", "value": int(feature["immigrant_id"].duplicated().sum())},
            {"metric": "covered_rows", "value": int((~feature["missing_flag"]).sum())},
            {"metric": "direct_source_rows", "value": int(feature["reconstruction_method"].eq("direct_country_score").sum())},
            {"metric": "approximated_rows", "value": int(feature["approximation_flag"].sum())},
            {"metric": "missing_rows", "value": int(feature["missing_flag"].sum())},
            {"metric": "invalid_score_rows", "value": int((~feature["missing_flag"] & ~feature["antisemitism_score"].between(0, 100)).sum())},
            {"metric": "historical_entity_rows", "value": int(feature["historical_entity_flag"].sum())},
            {"metric": "departure_rate_full_population", "value": float(feature["left_israel"].mean())},
            {"metric": "departure_rate_covered_population", "value": float(feature.loc[~feature["missing_flag"], "left_israel"].mean())},
        ]
    )
    validation.to_csv(PROCESSED_DIR / "antisemitism_validation_report.csv", index=False)

    chart_path = save_chart(levels)
    write_summary(feature, coverage, country, levels, correlations, divergences, chart_path)

    print("Antisemitism feature build complete")
    print(validation.to_string(index=False))
    print("\nCoverage by method:")
    print(coverage.sort_values("rows", ascending=False).to_string(index=False))
    print("\nDeparture by antisemitism level:")
    print(levels.to_string(index=False))
    print("\nOverlap correlations:")
    print(correlations.to_string(index=False))


if __name__ == "__main__":
    main()
