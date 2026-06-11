from __future__ import annotations

import argparse
import json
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
TEXT = "#303030"
GRID = "#E2E5E1"
RICH = "#2F6B4F"
SIMILAR = "#3E6FA8"
MODERATE = "#8FA8C8"
LOWER = "#B7C1C9"
BASELINE = "#666666"

CATEGORY_ORDER = [
    "Richer than Israel",
    "Similar economic level",
    "Moderately lower income origins",
    "Much lower income origins",
]
CATEGORY_LABELS = {
    "Richer than Israel": "Richer than Israel\n(ratio > 1.00)",
    "Similar economic level": "Similar economic level\n(0.75-1.00)",
    "Moderately lower income origins": "Moderately lower\nincome origins\n(0.40-0.75)",
    "Much lower income origins": "Much lower\nincome origins\n(ratio < 0.40)",
}
THRESHOLDS = {
    "richer_than_israel": "ratio > 1.00",
    "similar_economic_level": "0.75 <= ratio <= 1.00",
    "moderately_lower_income_origins": "0.40 <= ratio < 0.75",
    "much_lower_income_origins": "ratio < 0.40",
}


def load_feature(immigrants_path: Path, gap_features_path: Path) -> pd.DataFrame:
    immigrants = pd.read_csv(
        immigrants_path,
        usecols=["immigrant_id", OUTCOME_COL],
        low_memory=False,
    )
    gap = pd.read_csv(
        gap_features_path,
        usecols=[
            "immigrant_id",
            "origin_gdp_gap_ppp",
            "israel_gdp_gap_ppp",
            "gdp_gap_ratio",
            "gdp_gap_missing_flag",
            "source_matching_flag",
            "origin_gdp_gap_source_type",
        ],
        low_memory=False,
    )
    if immigrants["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id values found in immigrant outcome table.")
    if gap["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id values found in repaired GDP-gap table.")
    df = immigrants.merge(gap, on="immigrant_id", how="inner", validate="one_to_one")
    df["left_israel"] = pd.to_numeric(df[OUTCOME_COL], errors="coerce").eq(1)
    print("Duplicate immigrant IDs verified: none")
    return df


def presentation_sample(df: pd.DataFrame) -> pd.DataFrame:
    covered = df.loc[
        ~df["gdp_gap_missing_flag"]
        & df["gdp_gap_ratio"].notna()
        & df["origin_gdp_gap_ppp"].notna()
        & df["israel_gdp_gap_ppp"].notna()
    ].copy()
    if covered.empty:
        raise ValueError("No complete GDP-gap rows available for visualization.")
    allowed = {
        "world_bank_origin_world_bank_israel",
        "maddison_origin_maddison_israel",
    }
    unexpected = sorted(set(covered["source_matching_flag"].dropna()) - allowed)
    if unexpected:
        raise ValueError(f"Covered rows include non-source-matched GDP comparisons: {unexpected}")
    if covered["source_matching_flag"].isna().any():
        raise ValueError("Covered GDP-gap rows must preserve source matching flags.")
    return covered


def add_ratio_groups(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df.copy()
    ratio = grouped["gdp_gap_ratio"]
    conditions = [
        ratio.gt(1.0),
        ratio.ge(0.75) & ratio.le(1.0),
        ratio.ge(0.40) & ratio.lt(0.75),
        ratio.lt(0.40),
    ]
    grouped["economic_ratio_group"] = np.select(conditions, CATEGORY_ORDER, default=pd.NA)
    grouped["economic_ratio_group"] = pd.Categorical(
        grouped["economic_ratio_group"],
        categories=CATEGORY_ORDER,
        ordered=True,
    )
    return grouped


def compact_ppp(value: float) -> str:
    return f"${value / 1000:.1f}k"


def summarize_groups(df: pd.DataFrame) -> pd.DataFrame:
    grouped = add_ratio_groups(df)
    if grouped["economic_ratio_group"].isna().any():
        missing = int(grouped["economic_ratio_group"].isna().sum())
        raise ValueError(f"GDP-ratio categories are not exhaustive; uncategorized rows: {missing}")

    assigned_rows = int(grouped["economic_ratio_group"].notna().sum())
    if assigned_rows != len(grouped):
        raise ValueError("GDP-ratio category assignment failed exclusivity/exhaustiveness check.")

    stats = (
        grouped.groupby("economic_ratio_group", observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            departure_rate=("left_israel", "mean"),
            median_gdp_ratio=("gdp_gap_ratio", "median"),
            median_origin_gdp_ppp=("origin_gdp_gap_ppp", "median"),
            min_ratio=("gdp_gap_ratio", "min"),
            max_ratio=("gdp_gap_ratio", "max"),
        )
        .reindex(CATEGORY_ORDER)
        .reset_index()
    )
    if stats["rows"].isna().any():
        raise ValueError("One or more GDP-ratio groups has no rows.")
    stats["label"] = stats["economic_ratio_group"].map(CATEGORY_LABELS)
    print("GDP similarity ratio thresholds used:")
    print(json.dumps(THRESHOLDS, indent=2))
    print("Counts per category:")
    print(stats[["economic_ratio_group", "rows", "leavers", "departure_rate"]].to_string(index=False))
    print("Median GDP ratios per category:")
    print(stats[["economic_ratio_group", "median_gdp_ratio"]].to_string(index=False))
    print(f"Mutually exclusive and exhaustive categories verified: {assigned_rows:,} assigned rows")
    overall_rate = stats["leavers"].sum() / stats["rows"].sum()
    print(f"Final overall departure rate used in chart: {overall_rate:.6f} ({overall_rate:.1%})")
    richer_rows = int(stats.loc[stats["economic_ratio_group"].eq("Richer than Israel"), "rows"].iloc[0])
    print(f"Rows in 'Richer than Israel' group: {richer_rows:,}")
    return stats


def setup_style() -> None:
    plt.rcParams.update(
        {
            "axes.edgecolor": "#4A4A4A",
            "axes.linewidth": 0.8,
            "axes.titlesize": 17,
            "axes.labelsize": 12,
            "xtick.labelsize": 10,
            "ytick.labelsize": 11,
            "figure.facecolor": "white",
            "font.family": "DejaVu Sans",
        }
    )


def save_main_chart(stats: pd.DataFrame, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    overall_rate = stats["leavers"].sum() / stats["rows"].sum()
    highlight = stats["departure_rate"].idxmax()
    colors = [RICH, SIMILAR, MODERATE, LOWER]
    colors = [colors[idx] if idx == highlight else colors[idx] for idx in range(len(stats))]

    fig, ax = plt.subplots(figsize=(11.8, 6.5))
    x = np.arange(len(stats))
    bars = ax.bar(
        x,
        stats["departure_rate"],
        color=colors,
        width=0.62,
        edgecolor="none",
    )

    ax.set_title(
        "Departure Rates Were Highest From Economically Similar or Wealthier Origins",
        loc="left",
        pad=34,
        color=TEXT,
        fontweight="bold",
    )
    ax.text(
        0,
        1.045,
        "GDP measured before Aliyah using origin-country GDP and Israel GDP from the same reference year.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=11,
        color="#555555",
    )

    ax.set_xticks(x)
    ax.set_xticklabels(stats["label"])
    ax.set_ylabel("Departure rate")
    ax.set_xlabel("Origin GDP as a share of Israel GDP", labelpad=14)
    ax.set_ylim(0, max(0.42, stats["departure_rate"].max() + 0.085))
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.axhline(
        overall_rate,
        color=BASELINE,
        linewidth=1.0,
        linestyle=(0, (4, 4)),
        alpha=0.48,
        zorder=0,
    )
    ax.text(
        3.35,
        overall_rate + 0.012,
        f"Overall: {overall_rate:.0%}",
        ha="right",
        va="bottom",
        fontsize=10,
        color="#555555",
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5, "alpha": 0.88},
    )

    for idx, (bar, row) in enumerate(zip(bars, stats.itertuples(index=False))):
        rate = row.departure_rate
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            rate + 0.014,
            f"{rate:.0%}",
            ha="center",
            va="bottom",
            fontsize=23,
            fontweight="bold",
            color=TEXT,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.3, "alpha": 0.92},
            zorder=5,
        )
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            0.018,
            (
                f"n={int(row.rows):,}\n"
                f"median ratio {row.median_gdp_ratio:.2f}\n"
                f"origin GDP {compact_ppp(row.median_origin_gdp_ppp)}"
            ),
            ha="center",
            va="bottom",
            fontsize=8.8,
            color="white" if rate > 0.12 else "#303030",
            linespacing=1.2,
        )

    top = stats.loc[highlight]
    ax.annotate(
        "Highest departure rate",
        xy=(highlight, top["departure_rate"]),
        xytext=(highlight + 0.55, top["departure_rate"] + 0.055),
        ha="left",
        va="center",
        fontsize=10.5,
        color=TEXT,
        arrowprops={"arrowstyle": "->", "color": colors[highlight], "lw": 1.0, "alpha": 0.85},
    )

    fig.text(
        0.095,
        0.055,
        "Association only; not causal inference.",
        fontsize=10,
        color="#555555",
    )
    fig.subplots_adjust(left=0.095, right=0.975, bottom=0.24, top=0.79)
    out = output_dir / "gdp_gap_main_presentation_chart.png"
    fig.savefig(out, dpi=240)
    plt.close(fig)
    return out


def write_interpretation(stats: pd.DataFrame, output_dir: Path, chart_path: Path) -> None:
    total = int(stats["rows"].sum())
    leavers = int(stats["leavers"].sum())
    overall = leavers / total
    top = stats.loc[stats["departure_rate"].idxmax()]
    rich = stats.iloc[0]
    similar = stats.iloc[1]
    moderate = stats.iloc[2]
    lower = stats.iloc[3]
    summary = f"""# GDP-Gap Presentation Interpretation

Main chart: `{chart_path.name}`

## Lecturer-Facing Interpretation

The GDP similarity ratio compares each immigrant's origin-country GDP with Israel's GDP for the same Aliyah-year reference period: `origin GDP / Israel GDP`. A ratio above `1.0` means the origin economy was richer than Israel; values closer to `1.0` indicate economic similarity; lower values indicate poorer origin economies.

The chart shows that departure rates were highest among immigrants from economically stronger or similar origins. The highest departure category was `{top.economic_ratio_group}` with a departure rate of `{top.departure_rate:.1%}`. Immigrants from much lower-income origins had a lower departure rate of `{lower.departure_rate:.1%}`. This pattern suggests that GDP-gap may capture broader mobility conditions, outside options, professional transferability, and origin-country opportunity structures, not only raw origin-country wealth.

This finding is descriptive, not causal. The GDP-gap feature may proxy for country-level characteristics that also shape migration outcomes, such as education systems, labor-market similarity, passport power, migration networks, and the feasibility of return or onward migration. Its value is that it complements raw GDP by expressing origin wealth relative to Israel, making the economic comparison more directly interpretable.

## Plotting Summary

| Category | Threshold | Rows | Departure rate | Median GDP ratio | Median origin GDP PPP |
|---|---:|---:|---:|---:|---:|
| Richer than Israel | ratio > 1.00 | {int(rich.rows):,} | {rich.departure_rate:.1%} | {rich.median_gdp_ratio:.2f} | {compact_ppp(rich.median_origin_gdp_ppp)} |
| Similar economic level | 0.75-1.00 | {int(similar.rows):,} | {similar.departure_rate:.1%} | {similar.median_gdp_ratio:.2f} | {compact_ppp(similar.median_origin_gdp_ppp)} |
| Moderately lower income origins | 0.40-0.75 | {int(moderate.rows):,} | {moderate.departure_rate:.1%} | {moderate.median_gdp_ratio:.2f} | {compact_ppp(moderate.median_origin_gdp_ppp)} |
| Much lower income origins | ratio < 0.40 | {int(lower.rows):,} | {lower.departure_rate:.1%} | {lower.median_gdp_ratio:.2f} | {compact_ppp(lower.median_origin_gdp_ppp)} |

Presentation sample: `{total:,}` immigrants with repaired, source-matched GDP-gap coverage; `{leavers:,}` leavers; overall departure rate `{overall:.1%}`.
"""
    (output_dir / "gdp_gap_presentation_interpretation.md").write_text(summary, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--immigrants", default="data/processed/immigrants_clean_pre_2023.csv")
    parser.add_argument("--gap-features", default="data/features/gdp_gap_features_harmonized.csv")
    parser.add_argument("--figures", default="outputs/figures/pre_aliyah_gdp_gap")
    args = parser.parse_args()

    output_dir = Path(args.figures)
    output_dir.mkdir(parents=True, exist_ok=True)
    for old_png in output_dir.glob("*.png"):
        old_png.unlink()

    setup_style()
    df = load_feature(Path(args.immigrants), Path(args.gap_features))
    covered = presentation_sample(df)
    stats = summarize_groups(covered)
    chart_path = save_main_chart(stats, output_dir)
    write_interpretation(stats, output_dir, chart_path)
    stats.to_csv(output_dir / "gdp_gap_main_chart_stats.csv", index=False)
    print(
        json.dumps(
            {
                "chart": str(chart_path),
                "rows": int(stats["rows"].sum()),
                "richer_than_israel_rows": int(stats.loc[0, "rows"]),
                "overall_departure_rate": float(stats["leavers"].sum() / stats["rows"].sum()),
                "departure_rates": [
                    round(float(value), 4) for value in stats["departure_rate"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
