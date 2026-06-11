from __future__ import annotations

import argparse
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd


OUTCOME_COL = "האם עזב?"
PRIMARY = "#2F6B4F"
SECONDARY = "#3E6FA8"
MUTED = "#8FA8C8"
GRID = "#E3E3E3"
TEXT = "#303030"

COUNTRY_LABELS = {
    'בריה"מ': "Former USSR",
    "רוסיה": "Russia",
    "אוקראינה": "Ukraine",
    'ארה"ב': "United States",
    "צרפת": "France",
    "ארגנטינה": "Argentina",
    "בלארוס": "Belarus",
    "בריטניה": "United Kingdom",
    "קנדה": "Canada",
    "ברזיל": "Brazil",
}
FORMER_SOVIET_ORIGINS = {
    'בריה"מ',
    "רוסיה",
    "אוקראינה",
    "בלארוס",
    "אוזבקיסטאן",
    "קזחסטאן",
    "גאורגיה",
    "אזרביג'אן",
    "מולדביה",
    "לטביה",
    "קירגיזסטאן",
    "תורכמניסטאן",
    "ליטא",
}


def load_feature(
    immigrants_path: Path,
    base_gdp_path: Path,
    harmonized_path: Path,
) -> pd.DataFrame:
    immigrants = pd.read_csv(
        immigrants_path,
        usecols=["immigrant_id", OUTCOME_COL],
        low_memory=False,
    )
    base = pd.read_csv(
        base_gdp_path,
        usecols=["immigrant_id", "origin_country", "origin_country_iso3", "aliyah_year"],
        low_memory=False,
    )
    harmonized = pd.read_csv(harmonized_path, low_memory=False)
    df = (
        immigrants.merge(base, on="immigrant_id", how="inner", validate="one_to_one")
        .merge(harmonized, on="immigrant_id", how="inner", validate="one_to_one")
    )
    df["left_israel"] = pd.to_numeric(df[OUTCOME_COL], errors="coerce").eq(1)
    df["outcome_label"] = np.where(df["left_israel"], "Left Israel", "Stayed in Israel")
    return df


def aliyah_period(year: int) -> str:
    if year <= 1995:
        return "1990-1995"
    if year <= 2004:
        return "1996-2004"
    if year <= 2013:
        return "2005-2013"
    if year <= 2019:
        return "2014-2019"
    return "2020-2022"


def thousands(value: float, _position: int) -> str:
    return f"{value / 1000:.0f}k"


def compact_thousands(value: float) -> str:
    if value >= 100000:
        return f"{value / 1000:.0f}k"
    return f"{value / 1000:.1f}k"


def compact_dollars(value: float) -> str:
    rounded = value / 1000
    if rounded >= 10:
        return rf"\${rounded:.0f}k"
    return rf"\${rounded:.1f}k"


def sample_context(df: pd.DataFrame) -> tuple[int, int, float]:
    total = int(df["immigrant_id"].nunique())
    left = int(df["left_israel"].sum())
    rate = left / total if total else np.nan
    return total, left, rate


def setup_style() -> None:
    plt.rcParams.update(
        {
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
            "axes.titlesize": 18,
            "axes.labelsize": 13,
            "xtick.labelsize": 12,
            "ytick.labelsize": 12,
            "figure.facecolor": "white",
            "font.family": "DejaVu Sans",
        }
    )


def save_gdp_by_period_outcome(df: pd.DataFrame, output_dir: Path) -> None:
    covered = df.loc[df["final_origin_gdp_per_capita_ppp"].notna()].copy()
    total, left, overall_rate = sample_context(covered)
    stayed = total - left
    covered["aliyah_period"] = covered["aliyah_year"].map(aliyah_period)
    period_order = ["1990-1995", "1996-2004", "2005-2013", "2014-2019", "2020-2022"]
    outcome_order = ["Stayed in Israel", "Left Israel"]
    stats = (
        covered.groupby(["aliyah_period", "outcome_label"], observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
        )
        .reset_index()
    )
    stats["aliyah_period"] = pd.Categorical(stats["aliyah_period"], period_order, ordered=True)
    stats["outcome_label"] = pd.Categorical(stats["outcome_label"], outcome_order, ordered=True)
    stats = stats.sort_values(["aliyah_period", "outcome_label"])

    x = np.arange(len(period_order))
    width = 0.34
    fig, ax = plt.subplots(figsize=(10.4, 5.9))
    for label, offset, color in [
        ("Stayed in Israel", -width / 2, MUTED),
        ("Left Israel", width / 2, PRIMARY),
    ]:
        part = stats.loc[stats["outcome_label"].eq(label)].set_index("aliyah_period").reindex(period_order)
        bars = ax.bar(x + offset, part["median_gdp"], width, label=label, color=color)
        for idx, (bar, row) in enumerate(zip(bars, part.itertuples())):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 700,
                f"${row.median_gdp/1000:.0f}k",
                ha="center",
                va="bottom",
                fontsize=9,
                color=TEXT,
            )
            if row.rows < 100000 and idx in {1, 2, 4}:
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    1000,
                    f"n={int(row.rows/1000):.0f}k",
                    ha="center",
                    va="bottom",
                    fontsize=7,
                    color="white",
                )

    ax.set_xticks(x)
    ax.set_xticklabels(period_order)
    ax.set_ylim(0, 43000)
    ax.set_ylabel("Median origin GDP before Aliyah")
    ax.set_xlabel("Aliyah period")
    ax.set_title("Later Cohorts Show a Clearer GDP Gap Between Leavers and Stayers")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(thousands))
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.legend(frameon=False, ncols=2, loc="upper left")
    ax.annotate(
        "Separation becomes clearer\nafter 2005",
        xy=(2.18, 33000),
        xytext=(1.55, 35500),
        arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.4},
        fontsize=11,
        color=TEXT,
        ha="center",
    )
    fig.text(
        0.1,
        0.048,
        (
            f"GDP-covered sample: n={total:,}; stayed={stayed:,}; left={left:,} "
            f"({overall_rate:.0%}). GDP measured before Aliyah using origin country and Aliyah year."
        ),
        fontsize=9,
        color="#555555",
    )
    fig.subplots_adjust(left=0.1, right=0.98, bottom=0.22, top=0.86)
    fig.savefig(output_dir / "origin_gdp_by_aliyah_period_and_outcome.png", dpi=220)
    plt.close(fig)


def save_top_origin_leavers(df: pd.DataFrame, output_dir: Path) -> None:
    covered = df.loc[df["final_origin_gdp_per_capita_ppp"].notna()].copy()
    _, _, covered_rate = sample_context(covered)
    covered["origin_group_for_chart"] = covered["origin_country"].map(COUNTRY_LABELS).fillna(
        covered["origin_country"]
    )
    covered.loc[
        covered["origin_country"].isin(FORMER_SOVIET_ORIGINS), "origin_group_for_chart"
    ] = "Former Soviet origins"
    stats = (
        covered.groupby("origin_group_for_chart", observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            leave_rate=("left_israel", "mean"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
        )
        .sort_values("leavers", ascending=False)
        .head(7)
        .reset_index()
    )
    stats["origin_label"] = stats["origin_group_for_chart"]
    stats = stats.sort_values("leave_rate", ascending=True)
    shown_total = int(stats["rows"].sum())
    shown_left = int(stats["leavers"].sum())

    y = np.arange(len(stats))
    fig, ax = plt.subplots(figsize=(10, 5.7))
    bars = ax.barh(y, stats["leave_rate"], color=SECONDARY, alpha=0.9)
    ax.set_yticks(y)
    ylabels = [
        f"{row.origin_label}\n{compact_thousands(row.leavers)} leavers"
        for row in stats.itertuples()
    ]
    ax.set_yticklabels(ylabels)
    ax.set_xlim(0, 0.36)
    ax.set_xlabel("Departure rate")
    ax.set_title("Major Leaver Origins Differ in GDP and Departure Rates")
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="x", color=GRID, linewidth=0.7)

    for bar, row in zip(bars, stats.itertuples()):
        ax.text(
            bar.get_width() + 0.006,
            bar.get_y() + bar.get_height() / 2,
            f"{row.leave_rate:.0%}",
            ha="left",
            va="center",
            fontsize=11,
            fontweight="bold",
            color=TEXT,
        )
        ax.text(
            0.004,
            bar.get_y() + bar.get_height() / 2,
            f"GDP ${row.median_gdp/1000:.1f}k",
            ha="left",
            va="center",
            fontsize=10,
            color="white",
        )

    fig.text(
        0.23,
        0.062,
        (
            f"Shown origins: n={shown_total:,}; left={shown_left:,}. "
            f"GDP-covered sample overall departure: {covered_rate:.0%}."
        ),
        fontsize=9,
        color="#555555",
    )
    fig.text(
        0.23,
        0.038,
        "Association only; not causality.",
        fontsize=9,
        color="#555555",
    )
    fig.subplots_adjust(left=0.25, right=0.96, bottom=0.3, top=0.87)
    fig.savefig(output_dir / "top_origin_countries_gdp_and_departure.png", dpi=220)
    plt.close(fig)


def save_gdp_level_leave_rate(df: pd.DataFrame, output_dir: Path) -> None:
    covered = df.loc[df["final_origin_gdp_per_capita_ppp"].notna()].copy()
    total, left, overall_rate = sample_context(covered)
    level_order = ["Low GDP origins", "Medium GDP origins", "High GDP origins"]
    covered["gdp_level"] = pd.qcut(
        covered["final_origin_gdp_per_capita_ppp"],
        3,
        labels=level_order,
        duplicates="drop",
    )
    stats = (
        covered.groupby("gdp_level", observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leave_rate=("left_israel", "mean"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            min_gdp=("final_origin_gdp_per_capita_ppp", "min"),
            max_gdp=("final_origin_gdp_per_capita_ppp", "max"),
        )
        .reset_index()
    )
    stats["gdp_level"] = pd.Categorical(stats["gdp_level"], level_order, ordered=True)
    stats = stats.sort_values("gdp_level")
    label_map = {}
    for idx, row in enumerate(stats.itertuples()):
        if idx == len(stats) - 1:
            range_label = f"{compact_dollars(row.min_gdp)}+"
        else:
            range_label = f"{compact_dollars(row.min_gdp)}-{compact_dollars(row.max_gdp)}"
        label_map[row.gdp_level] = f"{row.gdp_level}\n({range_label})"
    colors = ["#AFC0D5", "#7294BD", SECONDARY]
    fig, ax = plt.subplots(figsize=(8.8, 5.8))
    bars = ax.bar(stats["gdp_level"].map(label_map), stats["leave_rate"], color=colors, width=0.62)
    ax.set_ylim(0, 0.34)
    ax.set_ylabel("Departure rate")
    ax.set_xlabel("Pre-Aliyah origin GDP level")
    ax.set_title("Higher-GDP Origin Groups Had Higher Departure Rates")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.axhline(overall_rate, color="#666666", linewidth=1.0, linestyle=(0, (4, 4)), alpha=0.65)
    ax.text(
        -0.42,
        overall_rate + 0.004,
        f"Overall departure rate: {overall_rate:.0%}",
        ha="left",
        va="bottom",
        fontsize=10,
        color="#555555",
    )
    for bar, row in zip(bars, stats.itertuples()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.01,
            f"{row.leave_rate:.0%}",
            ha="center",
            va="bottom",
            fontsize=20,
            fontweight="bold",
            color=TEXT,
        )
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            0.018,
            f"median {compact_dollars(row.median_gdp)}\nn={int(row.rows):,}",
            ha="center",
            va="bottom",
            fontsize=10,
            color="white",
            linespacing=1.25,
        )
    fig.text(
        0.12,
        0.055,
        f"GDP-covered sample: n={total:,}; left={left:,}. Association only; not causality.",
        fontsize=10,
        color="#555555",
    )
    fig.subplots_adjust(left=0.12, right=0.97, bottom=0.24, top=0.86)
    fig.savefig(output_dir / "departure_rate_by_simple_gdp_level.png", dpi=220)
    plt.close(fig)


def write_index(df: pd.DataFrame, output_dir: Path) -> None:
    covered = df.loc[df["final_origin_gdp_per_capita_ppp"].notna()].copy()
    covered["gdp_level"] = pd.qcut(
        covered["final_origin_gdp_per_capita_ppp"],
        3,
        labels=["Low GDP origins", "Medium GDP origins", "High GDP origins"],
        duplicates="drop",
    )
    level_stats = covered.groupby("gdp_level", observed=True).agg(
        rows=("immigrant_id", "size"),
        leave_rate=("left_israel", "mean"),
        median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
    )
    period = covered.copy()
    period["aliyah_period"] = period["aliyah_year"].map(aliyah_period)
    period_stats = period.groupby(["aliyah_period", "outcome_label"], observed=True).agg(
        rows=("immigrant_id", "size"),
        median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
    )
    top_origins = (
        covered.groupby("origin_country", observed=True)
        .agg(leavers=("left_israel", "sum"), leave_rate=("left_israel", "mean"))
        .sort_values("leavers", ascending=False)
        .head(10)
    )

    index = f"""# GDP Visualization Index

These visuals answer the research question: **After assigning each immigrant a pre-Aliyah GDP value based on origin country and Aliyah year, what can we learn about the relationship between origin-country GDP and leaving Israel?**

All charts are descriptive. They show association, not causality.

## 1. In Several Periods, Leavers Came From Higher-GDP Origins

File: `origin_gdp_by_aliyah_period_and_outcome.png`

Suggested slide title: **Origin GDP by Aliyah Period and Outcome**

What the chart shows: Median pre-Aliyah origin GDP is compared for stayers and leavers within broad Aliyah periods.

What we learn about leavers: In the middle periods, especially 1996-2004 and 2005-2013, leavers came from noticeably higher-GDP origin environments than stayers.

What we learn about stayers: Stayers are more concentrated in lower-GDP origin environments during the large post-Soviet era, but later cohorts also include higher-GDP origins.

What cannot be concluded: The chart does not prove that GDP caused leaving. Period composition, origin-country mix, family structure, and other variables may explain part of the difference.

Why this chart was selected: It directly answers whether the GDP-leaving relationship appears across time rather than only in the pooled dataset.

## 2. Main Leaver Origins Show Different GDP and Departure Profiles

File: `top_origin_countries_gdp_and_departure.png`

Suggested slide title: **Main Origins of Leavers: GDP and Departure Rate**

What the chart shows: Among the largest grouped origins/entities by number of leavers, each bar shows departure rate, with a short median pre-Aliyah GDP label.

What we learn about leavers: Large leaver groups include the combined former Soviet origins as well as high-GDP origins such as the United States, France, Canada, and the United Kingdom.

What we learn about stayers: Some very large origin groups have relatively lower departure rates, so country/entity context matters beyond GDP level alone.

What cannot be concluded: A country with a high departure rate is not necessarily high because of GDP. Country-specific migration channels, timing, and return options may matter.

Why this chart was selected: It keeps the story grounded in recognizable origin groups rather than only abstract GDP bins.

## 3. Higher-GDP Origin Groups Had Higher Departure Rates

File: `departure_rate_by_simple_gdp_level.png`

Suggested slide title: **Leaving by Low, Medium, and High Origin GDP**

What the chart shows: Covered origin GDP values are split into three immigrant-weighted groups: low, medium, and high. The departure rate is shown for each group.

What we learn about leavers: Departure is more common in the high-GDP origin group. The leave rate rises from `{level_stats.iloc[0].leave_rate:.1%}` in the low-GDP group to `{level_stats.iloc[-1].leave_rate:.1%}` in the high-GDP group.

What we learn about stayers: Stayers are proportionally more common in the low- and medium-GDP groups.

What cannot be concluded: This is not a causal ranking and should not be interpreted as individual wealth. GDP is a country-level context measure and may proxy for many other differences.

Why this chart was selected: It is the simplest lecturer-facing summary of the GDP-outcome relationship.

## Final Presentation Recommendation

Use two charts in the main presentation:

1. `departure_rate_by_simple_gdp_level.png` as the executive summary.
2. `origin_gdp_by_aliyah_period_and_outcome.png` to show the pattern over immigration periods.

Move `top_origin_countries_gdp_and_departure.png` to appendix/backup. Use it when lecturers ask which origin groups are driving the pattern.

## Source And Missingness Note

Origin GDP is available for `{covered.shape[0]:,}` rows. Historical GDP values are included for approved historical entities and remain source-flagged in the harmonized table. The charts should be described as descriptive associations only.
"""
    (output_dir / "gdp_visualization_index.md").write_text(index, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--immigrants", default="data/processed/immigrants_clean_pre_2023.csv")
    parser.add_argument("--base-gdp", default="data/features/gdp_pre_aliyah_features.csv")
    parser.add_argument(
        "--harmonized-gdp",
        default="data/features/gdp_pre_aliyah_features_harmonized.csv",
    )
    parser.add_argument("--figures", default="outputs/figures/pre_aliyah_gdp")
    args = parser.parse_args()

    output_dir = Path(args.figures)
    output_dir.mkdir(parents=True, exist_ok=True)
    for old_png in output_dir.glob("*.png"):
        old_png.unlink()

    setup_style()
    df = load_feature(Path(args.immigrants), Path(args.base_gdp), Path(args.harmonized_gdp))
    save_gdp_by_period_outcome(df, output_dir)
    save_top_origin_leavers(df, output_dir)
    save_gdp_level_leave_rate(df, output_dir)
    write_index(df, output_dir)
    print(f"Wrote time-and-origin GDP visuals to {output_dir}")


if __name__ == "__main__":
    main()
