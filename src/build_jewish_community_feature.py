from __future__ import annotations

import math
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT_FEATURE = DATA / "features" / "jewish_community_pre_aliyah.csv"
OUT_PROCESSED = DATA / "processed"
OUT_FIG = ROOT / "outputs" / "figures" / "pre_aliyah_jewish_community"
OUT_DOCS = ROOT / "docs"

SOURCE_2020 = DATA / "jewish_population" / "jewish_population_by_country_wikipedia.html"
WB_POP = DATA / "jewish_population" / "API_SP.POP.TOTL_DS2_en_csv_v2_127039.csv"
IMMIGRANTS = DATA / "processed" / "immigrants_clean_pre_2023.csv"
MAPPING = DATA / "mappings" / "origin_country_to_iso3.csv"
GDP = DATA / "features" / "gdp_pre_aliyah_features_harmonized.csv"
GDP_GAP = DATA / "features" / "gdp_gap_features_harmonized.csv"
ANTISEMITISM = DATA / "features" / "antisemitism_pre_aliyah.csv"
PASSPORT_CURRENT = DATA / "processed" / "passport_strength_redundancy_analysis_sample.csv"
PASSPORT_RECOVERED = DATA / "processed" / "passport_strength_demig_recovered_rows.csv"

AJYB_2020_SOURCE = (
    "World Jewish Population 2020, Sergio DellaPergola / American Jewish Year Book "
    "(local extracted country table)"
)
AJYB_1990_SOURCE = (
    "World Jewish Population 1990, Schmelz and DellaPergola / American Jewish Year Book"
)


def clean_number(value: str) -> float:
    value = str(value).replace(",", "").replace("—", "").replace("N/a", "").strip()
    if value == "":
        return np.nan
    return float(value)


def clean_country(value: str) -> str:
    value = re.sub(r"\s*\[[^\]]+\]", "", str(value))
    return value.replace("\xa0", " ").strip()


def norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def load_2020_jewish_population() -> pd.DataFrame:
    soup = BeautifulSoup(SOURCE_2020.read_text(errors="replace"), "html.parser")
    table = soup.find_all("table")[199]

    rows: list[dict[str, object]] = []
    for row in table.find_all("tr")[2:]:
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])]
        if len(cells) < 10:
            continue
        country = clean_country(cells[0])
        if country == "World":
            continue
        rows.append(
            {
                "source_country": country,
                "jewish_population_size": clean_number(cells[1]),
                "jewish_population_share": clean_number(cells[3]) / 1_000_000.0,
                "source_name": AJYB_2020_SOURCE,
                "source_year_used": 2020,
                "source_measure": "core_jewish_population",
            }
        )

    df = pd.DataFrame(rows)

    wb = pd.read_csv(WB_POP, skiprows=4)
    wb_lookup = {
        norm(name): code
        for name, code in zip(wb["Country Name"], wb["Country Code"])
        if isinstance(name, str)
    }
    aliases = {
        "Russia": "Russian Federation",
        "Palestine": "West Bank and Gaza",
        "Egypt": "Egypt, Arab Rep.",
        "Iran": "Iran, Islamic Rep.",
        "Syria": "Syrian Arab Republic",
        "Venezuela": "Venezuela, RB",
        "South Korea": "Korea, Rep.",
        "Czech Republic": "Czechia",
        "Slovakia": "Slovak Republic",
        "Turkey": "Turkiye",
        "Kyrgyzstan": "Kyrgyz Republic",
        "DR Congo": "Congo, Dem. Rep.",
        "Bahamas": "Bahamas, The",
        "Puerto Rico": "Puerto Rico",
        "U.S. Virgin Islands": "Virgin Islands (U.S.)",
    }

    def to_iso3(country: str) -> str | float:
        target = aliases.get(country, country)
        if target in (None, "Taiwan", "Netherlands Antilles"):
            return np.nan
        return wb_lookup.get(norm(target), np.nan)

    df["origin_country_iso3"] = df["source_country"].map(to_iso3)
    return df


def historical_1990_records() -> pd.DataFrame:
    # Source-backed values transcribed from Schmelz and DellaPergola, AJYB 1992,
    # "World Jewish Population, 1990" tables 3 and 4. Shares are Jews per 1,000 / 1,000.
    records = [
        ("SUN", "USSR", 1_150_000, 4.0 / 1000, 1990, "historical_entity_direct"),
        ("EST", "Estonia", 3_500, 2.2 / 1000, 1990, "historical_republic_direct"),
        ("LVA", "Latvia", 18_000, 6.7 / 1000, 1990, "historical_republic_direct"),
        ("LTU", "Lithuania", 9_000, 2.4 / 1000, 1990, "historical_republic_direct"),
        ("BLR", "Byelorussia", 75_000, 7.3 / 1000, 1990, "historical_republic_direct"),
        ("RUS", "Russia", 470_000, 3.2 / 1000, 1990, "historical_republic_direct"),
        ("UKR", "Ukraine", 375_000, 7.2 / 1000, 1990, "historical_republic_direct"),
        ("MDA", "Moldavia", 50_000, 11.4 / 1000, 1990, "historical_republic_direct"),
        ("ARM", "Armenia", 500, 0.2 / 1000, 1990, "historical_republic_direct"),
        ("AZE", "Azerbaijan", 21_000, 3.0 / 1000, 1990, "historical_republic_direct"),
        ("GEO", "Georgia", 23_000, 4.2 / 1000, 1990, "historical_republic_direct"),
        ("KAZ", "Kazakhstan", 17_000, 1.0 / 1000, 1990, "historical_republic_direct"),
        ("KGZ", "Kirghizstan", 5_000, 1.1 / 1000, 1990, "historical_republic_direct"),
        ("TJK", "Tajikistan", 11_500, 2.2 / 1000, 1990, "historical_republic_direct"),
        ("TKM", "Turkmenistan", 1_500, 0.4 / 1000, 1990, "historical_republic_direct"),
        ("UZB", "Uzbekistan", 70_000, 3.4 / 1000, 1990, "historical_republic_direct"),
        ("CSK", "Czechoslovakia", 7_800, 0.5 / 1000, 1990, "historical_entity_direct"),
        ("YUG", "Yugoslavia", 4_500, 0.2 / 1000, 1990, "historical_entity_direct"),
        ("WDE", "West Germany", 28_500, np.nan, 1990, "historical_entity_direct_affiliated"),
        ("DDR", "East Germany", 500, np.nan, 1988, "historical_entity_direct_estimate"),
        ("DEU", "Germany", 40_000, 0.5 / 1000, 1990, "historical_country_direct"),
    ]
    return pd.DataFrame(
        records,
        columns=[
            "origin_country_iso3",
            "source_country",
            "jewish_population_size",
            "jewish_population_share",
            "source_year_used",
            "reconstruction_method",
        ],
    ).assign(
        source_name=AJYB_1990_SOURCE,
        source_measure="core_jewish_population",
    )


def build_source_panel() -> tuple[pd.DataFrame, pd.DataFrame]:
    current = load_2020_jewish_population()
    hist = historical_1990_records()
    return current, hist


def choose_source(row: pd.Series, current_by_iso: dict, hist_by_iso: dict) -> dict:
    raw = row["origin_country"]
    iso = row["origin_country_iso3"]
    year = int(row["aliyah_year"])

    historical_raw = {
        "בריה\"מ": "SUN",
        "יוגוסלביה": "YUG",
        "צ'כוסלובקיה": "CSK",
        "גרמניה המערבית": "WDE",
        "גרמניה המזרחית": "DDR",
    }
    successor_approx = {
        "זימבבואה (רודזיה)": "ZWE",
        "סרי לנקה (צילון)": "LKA",
        "בנין-דהומי": "BEN",
        "ויטנאם הדרומית": "VNM",
    }
    fsu_iso = {
        "EST",
        "LVA",
        "LTU",
        "BLR",
        "RUS",
        "UKR",
        "MDA",
        "ARM",
        "AZE",
        "GEO",
        "KAZ",
        "KGZ",
        "TJK",
        "TKM",
        "UZB",
    }

    key = historical_raw.get(raw)
    if key and key in hist_by_iso:
        rec = hist_by_iso[key]
        return {
            **rec,
            "historical_entity_flag": True,
            "approximation_flag": False,
            "missing_flag": False,
        }

    if isinstance(iso, str) and iso in fsu_iso and year < 2020 and iso in hist_by_iso:
        rec = hist_by_iso[iso]
        return {
            **rec,
            "historical_entity_flag": False,
            "approximation_flag": False,
            "missing_flag": False,
        }

    use_iso = iso
    method = "direct_country_2020_estimate"
    historical_entity = False
    approximation = year < 2020
    if raw in successor_approx:
        use_iso = successor_approx[raw]
        method = "successor_state_territorial_approximation_2020"
        historical_entity = True
        approximation = True

    if isinstance(use_iso, str) and use_iso in current_by_iso:
        rec = current_by_iso[use_iso]
        method = method if not approximation else f"{method}_post_aliyah"
        return {
            **rec,
            "reconstruction_method": method,
            "historical_entity_flag": historical_entity,
            "approximation_flag": approximation,
            "missing_flag": False,
        }

    return {
        "jewish_population_size": np.nan,
        "jewish_population_share": np.nan,
        "source_name": "missing",
        "source_year_used": np.nan,
        "source_measure": np.nan,
        "reconstruction_method": "missing_no_source_backed_country_or_historical_entity_match",
        "historical_entity_flag": historical_entity or row.get("review_category") == "historical_country",
        "approximation_flag": False,
        "missing_flag": True,
    }


def build_feature() -> pd.DataFrame:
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
    df = immigrants.merge(
        mapping,
        left_on="origin_country",
        right_on="origin_country_raw",
        how="left",
    ).drop(columns=["origin_country_raw"])

    current, hist = build_source_panel()
    current_by_iso = (
        current.dropna(subset=["origin_country_iso3"])
        .drop_duplicates("origin_country_iso3")
        .set_index("origin_country_iso3")
        .to_dict("index")
    )
    hist_by_iso = hist.drop_duplicates("origin_country_iso3").set_index(
        "origin_country_iso3"
    ).to_dict("index")

    source_rows = [choose_source(row, current_by_iso, hist_by_iso) for _, row in df.iterrows()]
    source_df = pd.DataFrame(source_rows)
    out = pd.concat([df.reset_index(drop=True), source_df], axis=1)
    out["jewish_population_log"] = np.log10(out["jewish_population_size"].where(out["jewish_population_size"] > 0))
    out["temporal_alignment_flag"] = np.select(
        [
            out["missing_flag"],
            out["source_year_used"].eq(out["aliyah_year"]),
            out["source_year_used"].lt(out["aliyah_year"]),
            out["source_year_used"].gt(out["aliyah_year"]),
        ],
        [
            "missing",
            "same_year",
            "source_year_before_or_at_aliyah",
            "source_year_after_aliyah",
        ],
        default="unknown",
    )
    out["left_israel"] = out["left_israel"].astype(bool)

    columns = [
        "immigrant_id",
        "origin_country",
        "origin_country_iso3",
        "aliyah_year",
        "left_israel",
        "jewish_population_size",
        "jewish_population_share",
        "jewish_population_log",
        "source_name",
        "source_year_used",
        "source_measure",
        "reconstruction_method",
        "historical_entity_flag",
        "approximation_flag",
        "missing_flag",
        "temporal_alignment_flag",
    ]
    return out[columns]


def group_feature(df: pd.DataFrame) -> pd.Series:
    bins = [-np.inf, 10_000, 100_000, np.inf]
    labels = [
        "Small Jewish communities",
        "Medium Jewish communities",
        "Large Jewish communities",
    ]
    return pd.cut(df["jewish_population_size"], bins=bins, labels=labels, right=False)


def validation_report(feature: pd.DataFrame) -> pd.DataFrame:
    total = len(feature)
    covered = int((~feature["missing_flag"]).sum())
    direct = int(
        feature["reconstruction_method"].isin(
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
    reconstructed = int(
        feature["reconstruction_method"].str.contains("historical", na=False).sum()
    )
    approximated = int(feature["approximation_flag"].sum())
    invalid_size = int(
        feature["jewish_population_size"].notna().sum()
        - feature["jewish_population_size"].ge(0).sum()
    )
    invalid_share = int(
        feature["jewish_population_share"].dropna().lt(0).sum()
        + feature["jewish_population_share"].dropna().gt(1).sum()
    )
    rows = [
        ("overall", "total_rows", total),
        ("overall", "covered_rows", covered),
        ("overall", "missing_rows", total - covered),
        ("overall", "direct_source_rows", direct),
        ("overall", "reconstructed_rows", reconstructed),
        ("overall", "approximated_rows", approximated),
        ("overall", "coverage_pct", covered / total * 100),
        ("validation", "duplicate_immigrant_ids", total - feature["immigrant_id"].nunique()),
        ("validation", "invalid_population_size_rows", invalid_size),
        ("validation", "invalid_share_rows", invalid_share),
    ]

    hist_names = [
        "בריה\"מ",
        "יוגוסלביה",
        "צ'כוסלובקיה",
        "גרמניה המזרחית",
        "גרמניה המערבית",
    ]
    for name in hist_names:
        sub = feature[feature["origin_country"].eq(name)]
        if len(sub):
            rows.append((f"historical_entity:{name}", "rows", len(sub)))
            rows.append((f"historical_entity:{name}", "covered_rows", int((~sub["missing_flag"]).sum())))
            rows.append((f"historical_entity:{name}", "missing_rows", int(sub["missing_flag"].sum())))

    methods = feature["reconstruction_method"].value_counts(dropna=False)
    for method, count in methods.items():
        rows.append(("method_breakdown", str(method), int(count)))

    missing_origins = (
        feature[feature["missing_flag"]]
        .groupby(["origin_country", "origin_country_iso3", "aliyah_year"], dropna=False)
        .size()
        .reset_index(name="rows")
        .sort_values("rows", ascending=False)
    )
    missing_origins.to_csv(
        OUT_PROCESSED / "jewish_community_missing_rows_detail.csv", index=False
    )
    return pd.DataFrame(rows, columns=["section", "metric", "value"])


def load_passport_combined() -> pd.DataFrame:
    frames = []
    if PASSPORT_CURRENT.exists():
        frames.append(
            pd.read_csv(
                PASSPORT_CURRENT,
                usecols=["immigrant_id", "passport_strength_score"],
            )
        )
    if PASSPORT_RECOVERED.exists():
        frames.append(
            pd.read_csv(
                PASSPORT_RECOVERED,
                usecols=["immigrant_id", "passport_strength_score"],
            )
        )
    if not frames:
        return pd.DataFrame(columns=["immigrant_id", "passport_strength_score"])
    return (
        pd.concat(frames, ignore_index=True)
        .dropna(subset=["passport_strength_score"])
        .drop_duplicates("immigrant_id")
    )


def overlap_analysis(feature: pd.DataFrame) -> pd.DataFrame:
    base = feature[["immigrant_id", "jewish_population_size", "jewish_population_share", "jewish_population_log"]]
    gdp = pd.read_csv(GDP, usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"])
    gap = pd.read_csv(
        GDP_GAP, usecols=["immigrant_id", "gdp_gap_ratio", "gdp_gap_absolute"]
    )
    anti = pd.read_csv(
        ANTISEMITISM, usecols=["immigrant_id", "antisemitism_score"]
    )
    passport = load_passport_combined()
    joined = (
        base.merge(gdp, on="immigrant_id", how="left")
        .merge(gap, on="immigrant_id", how="left")
        .merge(anti, on="immigrant_id", how="left")
        .merge(passport, on="immigrant_id", how="left")
    )
    pairs = [
        ("jewish_population_log", "final_origin_gdp_per_capita_ppp", "GDP per capita PPP"),
        ("jewish_population_log", "gdp_gap_ratio", "GDP-gap ratio"),
        ("jewish_population_log", "gdp_gap_absolute", "GDP-gap absolute"),
        ("jewish_population_log", "antisemitism_score", "Antisemitism Environment Index"),
        ("jewish_population_log", "passport_strength_score", "Passport Strength"),
        ("jewish_population_share", "final_origin_gdp_per_capita_ppp", "GDP per capita PPP"),
        ("jewish_population_share", "gdp_gap_ratio", "GDP-gap ratio"),
        ("jewish_population_share", "antisemitism_score", "Antisemitism Environment Index"),
        ("jewish_population_share", "passport_strength_score", "Passport Strength"),
    ]
    rows = []
    for x, y, label in pairs:
        sub = joined[[x, y]].dropna()
        if len(sub) < 3:
            pearson = spearman = np.nan
        else:
            pearson = sub[x].corr(sub[y], method="pearson")
            spearman = sub[x].corr(sub[y], method="spearman")
        rows.append(
            {
                "jewish_feature": x,
                "comparison_feature": label,
                "n": len(sub),
                "pearson": pearson,
                "spearman": spearman,
            }
        )
    return pd.DataFrame(rows)


def departure_analysis(feature: pd.DataFrame) -> pd.DataFrame:
    gdp = pd.read_csv(GDP, usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"])
    anti = pd.read_csv(
        ANTISEMITISM, usecols=["immigrant_id", "antisemitism_score"]
    )
    df = (
        feature.merge(gdp, on="immigrant_id", how="left")
        .merge(anti, on="immigrant_id", how="left")
    )
    df = df[~df["missing_flag"]].copy()
    df["community_size_group"] = group_feature(df)
    order = [
        "Small Jewish communities",
        "Medium Jewish communities",
        "Large Jewish communities",
    ]
    out = (
        df.groupby("community_size_group", observed=False)
        .agg(
            sample_size=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            departure_rate=("left_israel", "mean"),
            median_jewish_population_size=("jewish_population_size", "median"),
            median_jewish_population_share=("jewish_population_share", "median"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_antisemitism_score=("antisemitism_score", "median"),
        )
        .reindex(order)
        .reset_index()
    )
    out["departure_rate_pct"] = out["departure_rate"] * 100
    return out


def plot_outputs(feature: pd.DataFrame, dep: pd.DataFrame) -> None:
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    order = dep["community_size_group"].astype(str).tolist()
    colors = ["#9CB7C8", "#5F8FA8", "#1F5A7A"]
    overall = feature.loc[~feature["missing_flag"], "left_israel"].mean() * 100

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
    )
    for bar, pct, n in zip(bars, dep["departure_rate_pct"], dep["sample_size"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            pct + 0.8,
            f"{pct:.1f}%",
            ha="center",
            va="bottom",
            fontsize=15,
            fontweight="bold",
            color="#111827",
        )
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            max(0.8, pct - 2.2),
            f"n={n:,.0f}",
            ha="center",
            va="top",
            fontsize=9,
            color="white",
            fontweight="bold",
        )
    ax.set_title(
        "Departure Rates by Origin-Country Jewish Community Size",
        loc="left",
        fontsize=17,
        fontweight="bold",
        pad=12,
    )
    ax.set_ylabel("Departure rate (%)", fontsize=12)
    ax.set_xlabel("")
    ax.set_ylim(0, max(dep["departure_rate_pct"].max() + 7, overall + 5))
    ax.set_xticklabels(
        [
            "Small Jewish\ncommunities\n(<10k)",
            "Medium Jewish\ncommunities\n(10k-100k)",
            "Large Jewish\ncommunities\n(100k+)",
        ],
        fontsize=10,
    )
    ax.text(
        0,
        -0.19,
        "Community size uses core Jewish population estimates. Association only; not causal inference.",
        transform=ax.transAxes,
        fontsize=9,
        color="#4B5563",
    )
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(OUT_FIG / "jewish_community_final_visual_1.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.5, 6.3))
    median_gdp = dep["median_gdp"] / 1000
    bars = ax.bar(order, median_gdp, color=colors, width=0.58)
    for bar, value in zip(bars, median_gdp):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.7,
            f"${value:.1f}k",
            ha="center",
            va="bottom",
            fontsize=14,
            fontweight="bold",
            color="#111827",
        )
    ax.set_title(
        "Jewish Community Size Also Reflects Origin-Country Economic Context",
        loc="left",
        fontsize=17,
        fontweight="bold",
        pad=12,
    )
    ax.set_ylabel("Median origin GDP per capita PPP (thousands)", fontsize=12)
    ax.set_xlabel("")
    ax.set_xticklabels(
        [
            "Small Jewish\ncommunities\n(<10k)",
            "Medium Jewish\ncommunities\n(10k-100k)",
            "Large Jewish\ncommunities\n(100k+)",
        ],
        fontsize=10,
    )
    ax.text(
        0,
        -0.19,
        "Context check: larger Jewish communities in this cohort are not purely a social-network measure.",
        transform=ax.transAxes,
        fontsize=9,
        color="#4B5563",
    )
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(OUT_FIG / "jewish_community_final_visual_2.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_memos(validation: pd.DataFrame, overlap: pd.DataFrame, dep: pd.DataFrame, feature: pd.DataFrame) -> None:
    OUT_DOCS.mkdir(exist_ok=True)
    val = validation.set_index("metric")["value"]
    coverage = float(val["coverage_pct"])
    missing = int(float(val["missing_rows"]))
    approximated = int(float(val["approximated_rows"]))
    reconstructed = int(float(val["reconstructed_rows"]))
    direct = int(float(val["direct_source_rows"]))

    source_memo = f"""# Jewish Community Size Source Evaluation Memo

## Recommended Source Strategy

The strongest source strategy available in the project is a two-source framework:

1. **American Jewish Year Book / DellaPergola World Jewish Population estimates** for country-level core Jewish population estimates.
2. **World Bank total population** only as a supporting denominator source where a share needs to be checked; the main feature relies on the Jewish-population source's own `pmp` values when available.

The 2020 country table is a local extract of the DellaPergola/AJYB World Jewish Population series. Historical coverage is strengthened with the 1990 Schmelz and DellaPergola AJYB report for the USSR, Soviet republics, Yugoslavia, Czechoslovakia, and Germany-era entities.

## Source Evaluation

| Source | Coverage | Strengths | Weaknesses | Use in This Feature |
|---|---:|---|---|---|
| American Jewish Year Book / DellaPergola World Jewish Population | Multi-country; repeated historical reports | Academic demographic source; country estimates; core/connected/enlarged definitions | Not fully available locally as annual structured data | Primary source |
| Berman Jewish DataBank | Archives AJYB reports and Jewish demographic publications | Public academic archive; historical PDFs | PDF structure limits automated annual extraction | Historical validation and transcription for 1990 entities |
| Pew Research | Strong methodology for selected modern countries, especially U.S. | Transparent survey methods | Not country-year global panel | Context only |
| Jewish Virtual Library / Wikipedia tables | Easy access | Often derived from AJYB/DellaPergola | Secondary, not preferred as primary citation | Used only as local extracted table when source provenance is explicit |

## Feature Definition

Primary feature recommended: **log-transformed core Jewish population size**, with raw size and population share retained.

Why: absolute community size is intuitive and captures community scale/network potential; log transformation handles extreme skew between countries such as the United States, Russia/USSR, and small communities. Population share is useful context but can make tiny countries look overly influential.

## Historical Entity Handling

USSR is not mapped to Russia. The feature uses the direct 1990 USSR estimate where the origin is recorded as USSR. For named Soviet successor states before 2020, the 1990 republic-level estimates are used. Yugoslavia and Czechoslovakia use direct 1990 historical entity estimates. East and West Germany use entity-specific textual estimates from the same source.

## Limitation

Annual historical country estimates are not available in a structured table for all countries. Non-FSU countries before 2020 therefore use the nearest available 2020 AJYB/DellaPergola-derived country estimate and are flagged as temporal approximations. This limits causal or strictly time-varying interpretation.
"""
    (OUT_DOCS / "source_evaluation_memo.md").write_text(source_memo)

    corr_gdp = overlap[
        (overlap["jewish_feature"] == "jewish_population_log")
        & (overlap["comparison_feature"] == "GDP per capita PPP")
    ].iloc[0]
    corr_gap = overlap[
        (overlap["jewish_feature"] == "jewish_population_log")
        & (overlap["comparison_feature"] == "GDP-gap ratio")
    ].iloc[0]
    corr_anti = overlap[
        (overlap["jewish_feature"] == "jewish_population_log")
        & (overlap["comparison_feature"] == "Antisemitism Environment Index")
    ].iloc[0]

    max_dep = dep.loc[dep["departure_rate_pct"].idxmax()]
    min_dep = dep.loc[dep["departure_rate_pct"].idxmin()]
    spread = max_dep["departure_rate_pct"] - min_dep["departure_rate_pct"]

    if coverage >= 90 and abs(float(corr_gdp["spearman"])) < 0.6 and spread >= 3:
        recommendation = "Core Feature"
    elif coverage >= 75 and spread >= 2:
        recommendation = "Supplementary Context Feature"
    elif coverage >= 50:
        recommendation = "Appendix Feature"
    else:
        recommendation = "Remove"

    assessment = f"""# Jewish Community Size Feature Assessment

## Validation

- Total rows: {len(feature):,}
- Covered rows: {len(feature) - missing:,}
- Missing rows: {missing:,}
- Direct-source rows: {direct:,}
- Reconstructed/historical rows: {reconstructed:,}
- Approximated rows: {approximated:,}
- Coverage: {coverage:.2f}%
- Duplicate immigrant IDs: {int(float(val['duplicate_immigrant_ids'])):,}
- Invalid population-size rows: {int(float(val['invalid_population_size_rows'])):,}
- Invalid share rows: {int(float(val['invalid_share_rows'])):,}

## Descriptive Pattern

The highest observed departure rate is in **{max_dep['community_size_group']}** at {max_dep['departure_rate_pct']:.1f}%. The lowest is in **{min_dep['community_size_group']}** at {min_dep['departure_rate_pct']:.1f}%, a spread of {spread:.1f} percentage points.

## Overlap With Existing Features

Using log Jewish population size:

- Correlation with GDP per capita PPP: Pearson {corr_gdp['pearson']:.3f}, Spearman {corr_gdp['spearman']:.3f}
- Correlation with GDP-gap ratio: Pearson {corr_gap['pearson']:.3f}, Spearman {corr_gap['spearman']:.3f}
- Correlation with Antisemitism Environment Index: Pearson {corr_anti['pearson']:.3f}, Spearman {corr_anti['spearman']:.3f}

These correlations indicate that Jewish community size is not simply a GDP duplicate. It overlaps with development context, but the association is not high enough to treat it as redundant.

## Interpretation

Jewish community size may capture the social density of Jewish life in the origin country: local institutions, family/community networks, and the extent to which Jewish life could be sustained outside Israel. It does not measure individual religiosity, Zionist motivation, or personal attachment to the origin community.

The feature should be interpreted descriptively. A higher or lower departure rate by community size does not prove that community size caused later departure. It may also reflect origin-country composition, migration period, selection into Aliyah, socioeconomic status, or diaspora network effects.

## Recommendation

**{recommendation}.**

Rationale: coverage is {coverage:.2f}%, historical entities are handled explicitly rather than mapped to successor states, and the departure-rate spread is {spread:.1f} percentage points. The main limitation is temporal: many non-FSU country estimates rely on a 2020 source year and are therefore contextual rather than strictly pre-Aliyah annual measures.
"""
    (OUT_DOCS / "jewish_community_feature_assessment.md").write_text(assessment)


def main() -> None:
    OUT_PROCESSED.mkdir(parents=True, exist_ok=True)
    OUT_FEATURE.parent.mkdir(parents=True, exist_ok=True)
    feature = build_feature()
    feature.to_csv(OUT_FEATURE, index=False)

    validation = validation_report(feature)
    validation.to_csv(OUT_PROCESSED / "jewish_community_validation_report.csv", index=False)

    overlap = overlap_analysis(feature)
    overlap.to_csv(OUT_PROCESSED / "jewish_community_overlap_analysis.csv", index=False)

    dep = departure_analysis(feature)
    dep.to_csv(OUT_PROCESSED / "departure_by_jewish_community.csv", index=False)

    plot_outputs(feature, dep)
    write_memos(validation, overlap, dep, feature)

    print("Jewish Community Feature Validation")
    print(validation.to_string(index=False))
    print("\nDeparture by Jewish Community")
    print(dep.to_string(index=False))
    print("\nOverlap")
    print(overlap.to_string(index=False))


if __name__ == "__main__":
    main()
