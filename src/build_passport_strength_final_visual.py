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
CURRENT_SAMPLE_PATH = ROOT / "data/processed/passport_strength_redundancy_analysis_sample.csv"
RECOVERED_PATH = ROOT / "data/processed/passport_strength_demig_recovered_rows.csv"
GDP_RAW_PATH = ROOT / "data/features/gdp_pre_aliyah_features_harmonized.csv"
WITHIN_GDP_PATH = ROOT / "data/processed/passport_strength_within_gdp_departure_rates.csv"
EFFECTS_PATH = ROOT / "data/processed/passport_strength_within_gdp_effect_sizes.csv"
INCREMENTAL_PATH = ROOT / "data/processed/passport_strength_incremental_information.csv"
COVERAGE_PATH = ROOT / "data/processed/passport_strength_maximum_coverage_summary.csv"

OUT_DIR = ROOT / "outputs/figures/pre_aliyah_passport"
DOC_PATH = ROOT / "docs/passport_strength_slide_interpretation.md"

TEXT = "#303030"
GRID = "#E5E5E5"
WEAK = "#8EA9BE"
STRONG = "#366C5A"
TREND = "#9C4E44"


def fmt_pp(value: float) -> str:
    return f"{value:.1f} pp"


def load_reconstructed_feature() -> pd.DataFrame:
    current = pd.read_csv(
        CURRENT_SAMPLE_PATH,
        usecols=["immigrant_id", "passport_strength_score", "passport_strength_source"],
        low_memory=False,
    )
    invalid_henley_zero = current["passport_strength_source"].eq("Henley") & current[
        "passport_strength_score"
    ].eq(0)
    current = current.loc[~invalid_henley_zero, ["immigrant_id", "passport_strength_score"]].copy()

    recovered = pd.read_csv(
        RECOVERED_PATH,
        usecols=["immigrant_id", "passport_strength_score"],
        low_memory=False,
    )
    recovered = recovered.loc[~recovered["immigrant_id"].isin(current["immigrant_id"])].copy()
    feature = pd.concat([current, recovered], ignore_index=True).drop_duplicates("immigrant_id")

    gdp = pd.read_csv(
        GDP_RAW_PATH,
        usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"],
        low_memory=False,
    )
    feature = feature.merge(gdp, on="immigrant_id", how="left", validate="one_to_one")
    feature = feature.dropna(subset=["passport_strength_score", "final_origin_gdp_per_capita_ppp"])
    feature = feature.loc[feature["final_origin_gdp_per_capita_ppp"].gt(0)].copy()
    feature["log_gdp"] = np.log(feature["final_origin_gdp_per_capita_ppp"])
    return feature


def sample_for_scatter(feature: pd.DataFrame, n: int = 6500) -> pd.DataFrame:
    if len(feature) <= n:
        return feature
    return feature.sample(n=n, random_state=42)


def draw_overlap_panel(ax: plt.Axes, feature: pd.DataFrame, pearson: float, spearman: float, coverage: float) -> None:
    sample = sample_for_scatter(feature)
    ax.scatter(
        sample["final_origin_gdp_per_capita_ppp"],
        sample["passport_strength_score"],
        s=10,
        alpha=0.18,
        color="#486C7C",
        linewidths=0,
    )
    x = feature["final_origin_gdp_per_capita_ppp"].to_numpy()
    y = feature["passport_strength_score"].to_numpy()
    log_x = np.log(x)
    coef = np.polyfit(log_x, y, deg=1)
    x_line = np.geomspace(np.nanmin(x), np.nanmax(x), 200)
    y_line = coef[0] * np.log(x_line) + coef[1]
    y_line = np.clip(y_line, 0, 200)
    ax.plot(x_line, y_line, color=TREND, linewidth=2.2)
    ax.set_xscale("log")
    ax.set_xlabel("Origin GDP per capita PPP (log scale)")
    ax.set_ylabel("Passport strength\nvisa-free destinations")
    ax.set_title(
        "Passport Strength Overlaps Strongly With Economic Development",
        loc="left",
        fontsize=13.5,
        fontweight="bold",
        pad=18,
        color=TEXT,
    )
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1000:.0f}k"))
    ax.text(
        0.04,
        0.96,
        (
            f"Pearson = {pearson:.3f}\n"
            f"Spearman = {spearman:.3f}\n"
            f"Coverage = {coverage:.2%}"
        ),
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=10,
        color=TEXT,
        bbox=dict(boxstyle="round,pad=0.38", facecolor="white", edgecolor="#D7DDD8"),
    )
    ax.text(
        0.04,
        0.12,
        "Stronger passports are generally\nassociated with wealthier origins.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=9.5,
        color="#4A4A4A",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F6F7F5", edgecolor="#D7DDD8"),
    )


def draw_within_gdp_panel(
    ax: plt.Axes, within: pd.DataFrame, effects: pd.DataFrame, pearson: float
) -> None:
    groups = ["Low GDP", "Medium GDP", "High GDP"]
    weak_rates = []
    strong_rates = []
    for group in groups:
        weak_rates.append(
            within.loc[
                within["gdp_group"].eq(group) & within["passport_level"].eq("Weak passports"),
                "departure_rate",
            ].iloc[0]
        )
        strong_rates.append(
            within.loc[
                within["gdp_group"].eq(group) & within["passport_level"].eq("Strong passports"),
                "departure_rate",
            ].iloc[0]
        )
    x = np.arange(len(groups))
    width = 0.34
    ax.bar(x - width / 2, weak_rates, width=width, color=WEAK, label="Weak passport")
    ax.bar(x + width / 2, strong_rates, width=width, color=STRONG, label="Strong passport")
    ax.set_xticks(x)
    ax.set_xticklabels(["Low GDP\norigins", "Medium GDP\norigins", "High GDP\norigins"])
    ax.set_ylabel("Departure rate")
    ax.set_title(
        "Departure Rate by Passport Strength Within GDP Groups",
        loc="left",
        fontsize=16,
        fontweight="bold",
        pad=28,
        color=TEXT,
    )
    ax.text(
        0,
        1.04,
        "Within similar economic environments, stronger passports are associated with higher departure rates.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10.5,
        color="#555555",
    )
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(0, max(strong_rates) + 0.15)
    ax.legend(frameon=False, loc="upper left", fontsize=10)
    for idx, (weak, strong) in enumerate(zip(weak_rates, strong_rates)):
        ax.text(idx - width / 2, weak + 0.008, f"{weak:.1%}", ha="center", va="bottom", fontsize=10, fontweight="bold", color=TEXT)
        ax.text(idx + width / 2, strong + 0.008, f"{strong:.1%}", ha="center", va="bottom", fontsize=10, fontweight="bold", color=TEXT)
        pp = effects.loc[effects["gdp_group"].eq(groups[idx]), "strong_minus_weak_pp"].iloc[0]
        ax.text(
            idx,
            max(weak, strong) + 0.045,
            f"+{fmt_pp(pp)}",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
            color=STRONG,
        )
    ax.text(
        0.985,
        0.98,
        (
            f"Strongly correlated with GDP (Pearson = {pearson:.2f}).\n"
            "Used as a supplementary mobility indicator,\n"
            "not a primary explanatory feature."
        ),
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9,
        color="#4A4A4A",
        linespacing=1.18,
        bbox=dict(boxstyle="round,pad=0.38", facecolor="white", edgecolor="#D7DDD8"),
    )


def save_visual() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    within = pd.read_csv(WITHIN_GDP_PATH)
    effects = pd.read_csv(EFFECTS_PATH)
    increment = pd.read_csv(INCREMENTAL_PATH)
    coverage = pd.read_csv(COVERAGE_PATH)
    gdp_corr = increment.loc[increment["comparison"].eq("Passport Strength vs GDP per capita PPP")].iloc[0]
    coverage_rate = coverage.loc[coverage["metric"].eq("coverage_after_rate"), "value"].iloc[0]

    fig, ax = plt.subplots(figsize=(11.8, 6.6))
    fig.suptitle(
        "Passport Strength Adds Mobility Context Beyond GDP",
        x=0.02,
        y=0.98,
        ha="left",
        fontsize=17,
        fontweight="bold",
        color=TEXT,
    )
    fig.text(
        0.02,
        0.93,
        "Supplementary feature: not a core explanatory variable, but useful for interpreting mobility opportunity.",
        ha="left",
        va="top",
        fontsize=10.5,
        color="#555555",
    )
    draw_within_gdp_panel(ax, within, effects, gdp_corr["pearson"])
    fig.text(
        0.50,
        0.075,
        (
            "Takeaway: Within similar economic environments, stronger passports are consistently associated with higher departure rates, "
            "suggesting mobility opportunity may add context beyond GDP alone."
        ),
        ha="center",
        va="bottom",
        fontsize=10,
        color="#4A4A4A",
        bbox=dict(boxstyle="round,pad=0.42", facecolor="#F6F7F5", edgecolor="#D7DDD8"),
    )
    fig.text(
        0.02,
        0.025,
        (
            f"Coverage: {coverage_rate:.2%} of immigrant records. Remaining missingness is historical-country specific "
            "and is not imputed using GDP-based assumptions."
        ),
        ha="left",
        va="bottom",
        fontsize=8.8,
        color="#666666",
    )
    fig.text(0.985, 0.025, "Association only; not causal inference.", ha="right", va="bottom", fontsize=8.8, color="#666666")
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.22, top=0.82)
    out = OUT_DIR / "passport_strength_final_visual.png"
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def write_interpretation(fig_path: Path) -> None:
    within = pd.read_csv(WITHIN_GDP_PATH)
    effects = pd.read_csv(EFFECTS_PATH)
    increment = pd.read_csv(INCREMENTAL_PATH)
    coverage = pd.read_csv(COVERAGE_PATH)
    gdp_corr = increment.loc[increment["comparison"].eq("Passport Strength vs GDP per capita PPP")].iloc[0]
    coverage_rate = coverage.loc[coverage["metric"].eq("coverage_after_rate"), "value"].iloc[0]
    DOC_PATH.write_text(
        f"""# Passport Strength Slide Interpretation

Passport Strength is retained as a supplementary mobility-opportunity feature, not a core explanatory feature.

The chart shows why Passport Strength is retained only as a supplementary feature. It is strongly correlated with economic development: Pearson correlation with GDP is {gdp_corr['pearson']:.3f}, Spearman correlation is {gdp_corr['spearman']:.3f}, and reconstructed coverage is {coverage_rate:.2%}. This means the feature should not be interpreted as independent from GDP.

The grouped bars show why the feature is still useful. Within low-, medium-, and high-GDP origin groups, immigrants from strong-passport countries had higher departure rates than immigrants from weak-passport countries:

- Low GDP: +{effects.loc[effects['gdp_group'].eq('Low GDP'), 'strong_minus_weak_pp'].iloc[0]:.2f} percentage points
- Medium GDP: +{effects.loc[effects['gdp_group'].eq('Medium GDP'), 'strong_minus_weak_pp'].iloc[0]:.2f} percentage points
- High GDP: +{effects.loc[effects['gdp_group'].eq('High GDP'), 'strong_minus_weak_pp'].iloc[0]:.2f} percentage points

Interpretation: Passport Strength likely captures mobility opportunity, ease of relocation, and access to alternative destinations beyond economic development alone. The finding is descriptive and should not be presented as causal.

Figure: `{fig_path.relative_to(ROOT)}`
""",
        encoding="utf-8",
    )


def main() -> None:
    fig_path = save_visual()
    write_interpretation(fig_path)
    print(f"Saved {fig_path}")
    print(f"Saved {DOC_PATH}")


if __name__ == "__main__":
    main()
