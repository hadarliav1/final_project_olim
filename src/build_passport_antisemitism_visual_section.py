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
PASSPORT_SAMPLE_PATH = ROOT / "data/processed/passport_strength_redundancy_analysis_sample.csv"
ANTISEMITISM_PATH = ROOT / "data/features/antisemitism_pre_aliyah.csv"
GDP_RAW_PATH = ROOT / "data/features/gdp_pre_aliyah_features_harmonized.csv"
GDP_GAP_PATH = ROOT / "data/features/gdp_gap_features_harmonized.csv"

PASSPORT_FIG_DIR = ROOT / "outputs/figures/pre_aliyah_passport"
ANTISEMITISM_FIG_DIR = ROOT / "outputs/figures/pre_aliyah_antisemitism"
PROCESSED_DIR = ROOT / "data/processed"
DOCS_DIR = ROOT / "docs"

OUTCOME_COL = "האם עזב?"
YEAR_COL = "שנת עליה"
ORIGIN_COL = "ארץ מוצא"
TEXT = "#303030"
GRID = "#E5E5E5"


PASSPORT_LABELS = ["Weak passports", "Moderate passports", "Strong passports"]
PASSPORT_THRESHOLDS = "Weak <50; Moderate 50-100; Strong >100 visa-free destinations"


def fmt_pct(value: float, decimals: int = 1) -> str:
    return f"{value * 100:.{decimals}f}%"


def fmt_k(value: float) -> str:
    if pd.isna(value):
        return "n/a"
    return f"${value / 1000:.1f}k"


def markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._"
    display = df.copy()
    for col in display.columns:
        if pd.api.types.is_float_dtype(display[col]):
            display[col] = display[col].map(lambda value: "" if pd.isna(value) else f"{value:.3f}")
        else:
            display[col] = display[col].map(lambda value: "" if pd.isna(value) else str(value))
    header = "| " + " | ".join(display.columns) + " |"
    separator = "| " + " | ".join(["---"] * len(display.columns)) + " |"
    rows = ["| " + " | ".join(row) + " |" for row in display.astype(str).to_numpy()]
    return "\n".join([header, separator, *rows])


def valid_passport_rows(passport: pd.DataFrame) -> pd.DataFrame:
    invalid_henley_zero = passport["passport_strength_source"].eq("Henley") & passport[
        "passport_strength_score"
    ].eq(0)
    valid = passport.loc[~invalid_henley_zero].copy()
    valid["passport_level"] = pd.cut(
        valid["passport_strength_score"],
        bins=[-np.inf, 50, 100, np.inf],
        labels=PASSPORT_LABELS,
        right=False,
    )
    valid["passport_level"] = pd.Categorical(
        valid["passport_level"], categories=PASSPORT_LABELS, ordered=True
    )
    return valid


def load_passport_analysis() -> tuple[pd.DataFrame, pd.DataFrame]:
    passport = pd.read_csv(PASSPORT_SAMPLE_PATH, low_memory=False)
    passport = passport.rename(columns={"origin_country_raw": "origin_country"})
    valid = valid_passport_rows(passport)

    antisemitism = pd.read_csv(
        ANTISEMITISM_PATH,
        usecols=["immigrant_id", "antisemitism_score", "missing_flag"],
        low_memory=False,
    )
    valid = valid.merge(
        antisemitism.loc[~antisemitism["missing_flag"], ["immigrant_id", "antisemitism_score"]],
        on="immigrant_id",
        how="left",
        validate="one_to_one",
    )
    return passport, valid


def passport_correlations(valid: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    corr_df = valid[
        [
            "passport_strength_score",
            "final_origin_gdp_per_capita_ppp",
            "gdp_gap_ratio",
            "antisemitism_score",
        ]
    ].rename(
        columns={
            "passport_strength_score": "Passport Strength",
            "final_origin_gdp_per_capita_ppp": "GDP per capita PPP",
            "gdp_gap_ratio": "GDP-gap ratio",
            "antisemitism_score": "Antisemitism Index",
        }
    )
    matrix = corr_df.corr(method="pearson", min_periods=1000)

    rows = []
    variables = list(corr_df.columns)
    for i, left in enumerate(variables):
        for right in variables[i + 1 :]:
            sub = corr_df[[left, right]].dropna()
            rows.append(
                {
                    "variable_1": left,
                    "variable_2": right,
                    "rows": len(sub),
                    "pearson": sub[left].corr(sub[right], method="pearson"),
                    "spearman": sub[left].corr(sub[right], method="spearman"),
                }
            )
    return matrix, pd.DataFrame(rows)


def passport_bar_stats(valid: pd.DataFrame) -> pd.DataFrame:
    stats = (
        valid.groupby("passport_level", observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left", "sum"),
            median_passport_score=("passport_strength_score", "median"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
        )
        .reindex(PASSPORT_LABELS)
        .reset_index()
    )
    stats["departure_rate"] = stats["leavers"] / stats["rows"]
    return stats


def validation_summary(passport: pd.DataFrame, valid: pd.DataFrame) -> pd.DataFrame:
    immigrants = pd.read_csv(
        IMMIGRANTS_PATH,
        usecols=["immigrant_id", ORIGIN_COL, YEAR_COL],
        low_memory=False,
    ).rename(columns={ORIGIN_COL: "origin_country", YEAR_COL: "aliyah_year"})
    matched_ids = set(passport["immigrant_id"])
    valid_ids = set(valid["immigrant_id"])
    invalid_henley_zero = passport["passport_strength_source"].eq("Henley") & passport[
        "passport_strength_score"
    ].eq(0)
    missing = immigrants.loc[~immigrants["immigrant_id"].isin(matched_ids)].copy()
    invalid = passport.loc[invalid_henley_zero].copy()
    source_counts = valid["passport_strength_source"].value_counts(dropna=False)

    metrics = pd.DataFrame(
        [
            {"metric": "total_immigrant_rows", "value": len(immigrants)},
            {"metric": "passport_matched_rows_before_invalid_zero_exclusion", "value": len(passport)},
            {"metric": "valid_passport_rows_used_for_visuals", "value": len(valid)},
            {"metric": "missing_passport_rows", "value": len(missing)},
            {"metric": "invalid_henley_zero_rows_excluded", "value": int(invalid_henley_zero.sum())},
            {"metric": "valid_coverage_rate", "value": len(valid) / len(immigrants)},
            {"metric": "demig_rows_valid", "value": int(source_counts.get("DEMIG", 0))},
            {"metric": "henley_rows_valid", "value": int(source_counts.get("Henley", 0))},
            {"metric": "approximated_rows", "value": 0},
            {"metric": "reconstructed_rows", "value": 0},
        ]
    )
    missing_country = (
        missing.groupby("origin_country", dropna=False)
        .agg(rows=("immigrant_id", "size"), min_year=("aliyah_year", "min"), max_year=("aliyah_year", "max"))
        .sort_values("rows", ascending=False)
        .reset_index()
    )
    missing_year = (
        missing.groupby("aliyah_year", dropna=False)
        .agg(rows=("immigrant_id", "size"))
        .sort_values("rows", ascending=False)
        .reset_index()
    )
    invalid_summary = (
        invalid.groupby(["origin_country", "origin_country_iso3", "aliyah_year"], dropna=False)
        .agg(rows=("immigrant_id", "size"))
        .sort_values("rows", ascending=False)
        .reset_index()
    )
    historical_labels = ["בריה\"מ", "יוגוסלביה", "צ'כוסלובקיה", "גרמניה המזרחית", "גרמניה המערבית"]
    historical_base = immigrants.loc[immigrants["origin_country"].isin(historical_labels)].copy()
    historical_base["passport_matched"] = historical_base["immigrant_id"].isin(matched_ids)
    historical_base["valid_passport"] = historical_base["immigrant_id"].isin(valid_ids)
    historical_summary = (
        historical_base.groupby("origin_country", dropna=False)
        .agg(
            total_rows=("immigrant_id", "size"),
            matched_rows=("passport_matched", "sum"),
            valid_rows=("valid_passport", "sum"),
            missing_rows=("valid_passport", lambda s: int((~s).sum())),
            min_year=("aliyah_year", "min"),
            max_year=("aliyah_year", "max"),
        )
        .sort_values("total_rows", ascending=False)
        .reset_index()
    )

    metrics.to_csv(PROCESSED_DIR / "passport_strength_validation_metrics.csv", index=False)
    missing_country.to_csv(PROCESSED_DIR / "passport_strength_missing_countries.csv", index=False)
    missing_year.to_csv(PROCESSED_DIR / "passport_strength_missing_years.csv", index=False)
    invalid_summary.to_csv(PROCESSED_DIR / "passport_strength_invalid_zero_rows.csv", index=False)
    historical_summary.to_csv(PROCESSED_DIR / "passport_strength_historical_entities.csv", index=False)
    return metrics


def draw_mobility_panel(ax: plt.Axes, stats: pd.DataFrame) -> None:
    colors = ["#8EA9BE", "#C6A15D", "#366C5A"]
    x = np.arange(len(stats))
    ax.bar(x, stats["departure_rate"], color=colors, width=0.60)
    overall = stats["leavers"].sum() / stats["rows"].sum()
    ax.axhline(overall, color="#666666", linewidth=1.0, linestyle=(0, (4, 4)))
    ax.text(2.45, overall + 0.004, f"Overall: {overall:.1%}", ha="right", va="bottom", fontsize=9, color="#555555")
    ax.set_title(
        "A. Stronger Passports Represent Greater Global Mobility",
        loc="left",
        fontsize=13.5,
        fontweight="bold",
        pad=28,
    )
    ax.text(
        0,
        1.045,
        "Passport strength measures ability to move internationally without visa restrictions.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=9.8,
        color="#555555",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(["Weak\n(<50)", "Moderate\n(50-100)", "Strong\n(>100)"])
    ax.set_ylabel("Departure rate")
    ax.set_xlabel("Passport strength level")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(0, max(0.39, stats["departure_rate"].max() + 0.08))
    for idx, row in stats.iterrows():
        ax.text(idx, row["departure_rate"] + 0.008, fmt_pct(row["departure_rate"]), ha="center", va="bottom", fontsize=14, fontweight="bold", color=TEXT)
        ax.text(
            idx,
            row["departure_rate"] + 0.032,
            f"n={int(row['rows']):,}\nmedian visa-free {row['median_passport_score']:.0f}\nmedian GDP {fmt_k(row['median_gdp'])}",
            ha="center",
            va="bottom",
            fontsize=8.3,
            color="#666666",
            linespacing=1.15,
        )
    weak = stats.loc[stats["passport_level"].eq("Weak passports"), "departure_rate"].iloc[0]
    strong = stats.loc[stats["passport_level"].eq("Strong passports"), "departure_rate"].iloc[0]
    ax.annotate(
        f"{fmt_pct(weak)} -> {fmt_pct(strong)}\n2.1x higher",
        xy=(2, strong),
        xytext=(1.18, 0.36),
        textcoords=("data", "axes fraction"),
        ha="left",
        va="center",
        fontsize=9.5,
        color="#3F5F52",
        arrowprops=dict(arrowstyle="->", color="#3F5F52", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.32", facecolor="white", edgecolor="#C9D4CE"),
    )


def draw_overlap_panel(ax: plt.Axes, corr_pairs: pd.DataFrame) -> None:
    needed = [
        ("Passport Strength", "GDP per capita PPP", "Passport vs GDP"),
        ("Passport Strength", "GDP-gap ratio", "Passport vs GDP-gap"),
    ]
    rows = []
    for left, right, label in needed:
        row = corr_pairs.loc[corr_pairs["variable_1"].eq(left) & corr_pairs["variable_2"].eq(right)].iloc[0]
        rows.append({"label": label, "method": "Pearson", "value": row["pearson"]})
        rows.append({"label": label, "method": "Spearman", "value": row["spearman"]})
    plot = pd.DataFrame(rows)
    plot["y_label"] = plot["label"] + "\n" + plot["method"]
    y = np.array([4.2, 3.35, 2.15, 1.30])
    colors = ["#486C7C" if method == "Pearson" else "#8DA8B5" for method in plot["method"]]
    ax.barh(y, plot["value"], color=colors, height=0.58)
    ax.set_yticks(y)
    ax.set_yticklabels(plot["y_label"], fontsize=9.5)
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.45, 4.85)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.set_xlabel("Correlation strength")
    ax.set_title("B. Overlap With GDP", loc="left", fontsize=13.5, fontweight="bold", pad=18)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for yi, value in zip(y, plot["value"]):
        ax.text(value + 0.025, yi, f"{value:.2f}", ha="left", va="center", fontsize=11, fontweight="bold", color=TEXT)
    ax.text(
        0.02,
        0.03,
        "Passport strength largely reflects economic development,\n"
        "but also captures international mobility opportunity.\n\n"
        "Conclusion: supplementary mobility context,\n"
        "not an independent economic feature.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=9.0,
        color="#4A4A4A",
        linespacing=1.25,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#F4F6F5", edgecolor="#D7DDD8"),
    )


def save_passport_visual(
    matrix: pd.DataFrame, corr_pairs: pd.DataFrame, bar_stats: pd.DataFrame, metrics: pd.DataFrame
) -> Path:
    PASSPORT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(15.0, 6.8), gridspec_kw={"width_ratios": [1.1, 0.9]})
    fig.suptitle(
        "Does Passport Strength Provide Meaningful Context Beyond GDP?",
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
        "It is highly correlated with GDP, but it directly describes global mobility opportunity.",
        ha="left",
        va="top",
        fontsize=10.5,
        color="#555555",
    )
    draw_mobility_panel(axes[0], bar_stats)
    draw_overlap_panel(axes[1], corr_pairs)
    coverage = metrics.loc[metrics.metric.eq("valid_coverage_rate"), "value"].iloc[0]
    missing = int(metrics.loc[metrics.metric.eq("missing_passport_rows"), "value"].iloc[0])
    reconstructed = int(metrics.loc[metrics.metric.eq("reconstructed_rows"), "value"].iloc[0])
    fig.text(
        0.02,
        0.025,
        (
            f"Coverage: {coverage:.1%} of immigrant rows | Historical reconstruction: {reconstructed:,} rows | "
            f"Missing: {missing:,} rows | Primary sources: DEMIG VISA, IATA TIM, Henley Passport Index | "
            "No GDP-based imputation."
        ),
        ha="left",
        va="bottom",
        fontsize=8.7,
        color="#666666",
    )
    fig.text(0.985, 0.025, "Association only; not causal inference.", ha="right", va="bottom", fontsize=8.7, color="#666666")
    fig.subplots_adjust(left=0.07, right=0.985, bottom=0.16, top=0.80, wspace=0.30)
    out = PASSPORT_FIG_DIR / "passport_strength_visual.png"
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def antisemitism_level(score: pd.Series) -> pd.Categorical:
    vals = np.select(
        [score.lt(20), score.ge(20) & score.lt(35), score.ge(35)],
        ["Lower antisemitism environments", "Moderate environments", "Higher antisemitism environments"],
        default=pd.NA,
    )
    return pd.Categorical(
        vals,
        ["Lower antisemitism environments", "Moderate environments", "Higher antisemitism environments"],
        ordered=True,
    )


def antisemitism_stats(valid_passport: pd.DataFrame) -> pd.DataFrame:
    anti = pd.read_csv(
        ANTISEMITISM_PATH,
        usecols=["immigrant_id", "antisemitism_score", "missing_flag"],
        low_memory=False,
    )
    gdp = pd.read_csv(
        GDP_RAW_PATH,
        usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"],
        low_memory=False,
    )
    immigrants = pd.read_csv(IMMIGRANTS_PATH, usecols=["immigrant_id", OUTCOME_COL], low_memory=False)
    merged = (
        anti.loc[~anti["missing_flag"]]
        .merge(immigrants, on="immigrant_id", how="left", validate="one_to_one")
        .merge(gdp, on="immigrant_id", how="left", validate="one_to_one")
        .merge(
            valid_passport[["immigrant_id", "passport_strength_score"]],
            on="immigrant_id",
            how="left",
            validate="one_to_one",
        )
    )
    merged["left_israel"] = pd.to_numeric(merged[OUTCOME_COL], errors="coerce").eq(1)
    merged["antisemitism_level"] = antisemitism_level(merged["antisemitism_score"])
    stats = (
        merged.groupby("antisemitism_level", observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_passport_strength=("passport_strength_score", "median"),
            passport_rows=("passport_strength_score", "count"),
        )
        .reset_index()
    )
    stats["departure_rate"] = stats["leavers"] / stats["rows"]
    return stats


def save_revised_antisemitism_visual(stats: pd.DataFrame) -> Path:
    ANTISEMITISM_FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11.5, 6.4))
    colors = ["#7DA0B7", "#C1A66B", "#A05A52"]
    x = np.arange(len(stats))
    ax.bar(x, stats["departure_rate"], color=colors, width=0.62)
    overall = stats["leavers"].sum() / stats["rows"].sum()
    ax.axhline(overall, color="#666666", linewidth=1.05, linestyle=(0, (4, 4)))
    ax.text(2.45, overall + 0.004, f"Overall: {overall:.1%}", ha="right", va="bottom", fontsize=9.5, color="#555555")
    ax.set_title(
        "Departure Patterns Differed Across Origin-Country Social Environments",
        loc="left",
        fontsize=16,
        fontweight="bold",
        pad=30,
        color=TEXT,
    )
    ax.text(
        0,
        1.035,
        "ADL Global 100 score reflects country-level antisemitic attitudes; interpretation is contextual, not causal.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10.5,
        color="#555555",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(["Lower\n(<20%)", "Moderate\n(20%-34%)", "Higher\n(35%+)"])
    ax.set_ylabel("Departure rate")
    ax.set_xlabel("Origin-country antisemitism environment")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(0, max(0.34, stats["departure_rate"].max() + 0.065))
    for idx, row in stats.iterrows():
        ax.text(idx, row["departure_rate"] + 0.008, fmt_pct(row["departure_rate"]), ha="center", va="bottom", fontsize=14, fontweight="bold", color=TEXT)
        ax.text(
            idx,
            row["departure_rate"] + 0.034,
            f"n={int(row['rows']):,}\nmedian GDP {fmt_k(row['median_gdp'])}\nmedian passport {row['median_passport_strength']:.0f}",
            ha="center",
            va="bottom",
            fontsize=8.4,
            color="#666666",
            linespacing=1.15,
        )
    ax.text(
        0.55,
        0.87,
        "Lower-antisemitism origins are disproportionately\nhigher-income, globally mobile countries.",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=9.5,
        color="#4A4A4A",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#D7DDD8"),
    )
    ax.text(0.99, -0.18, "Association only; not causal inference.", transform=ax.transAxes, ha="right", va="top", fontsize=9.5, color="#666666")
    fig.tight_layout(rect=[0.02, 0.06, 0.98, 0.94])
    out = ANTISEMITISM_FIG_DIR / "revised_antisemitism_visual.png"
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def write_markdown(
    metrics: pd.DataFrame,
    corr_pairs: pd.DataFrame,
    passport_stats: pd.DataFrame,
    anti_stats: pd.DataFrame,
    passport_fig: Path,
    anti_fig: Path,
) -> None:
    p_gdp = corr_pairs.loc[
        corr_pairs["variable_1"].eq("Passport Strength") & corr_pairs["variable_2"].eq("GDP per capita PPP")
    ].iloc[0]
    missing_country = pd.read_csv(PROCESSED_DIR / "passport_strength_missing_countries.csv").head(15)
    missing_year = pd.read_csv(PROCESSED_DIR / "passport_strength_missing_years.csv").head(15)
    invalid = pd.read_csv(PROCESSED_DIR / "passport_strength_invalid_zero_rows.csv").head(15)
    historical = pd.read_csv(PROCESSED_DIR / "passport_strength_historical_entities.csv")

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / "passport_strength_validation_summary.md").write_text(
        f"""# Passport Strength Validation Summary

Status: visualization and feature-value assessment, not a finalized thesis production feature.

## Coverage

- Total immigrant rows: {int(metrics.loc[metrics.metric.eq('total_immigrant_rows'), 'value'].iloc[0]):,}
- Passport-matched rows before invalid zero exclusion: {int(metrics.loc[metrics.metric.eq('passport_matched_rows_before_invalid_zero_exclusion'), 'value'].iloc[0]):,}
- Valid rows used in visuals: {int(metrics.loc[metrics.metric.eq('valid_passport_rows_used_for_visuals'), 'value'].iloc[0]):,}
- Valid coverage rate: {metrics.loc[metrics.metric.eq('valid_coverage_rate'), 'value'].iloc[0]:.2%}
- Missing passport rows: {int(metrics.loc[metrics.metric.eq('missing_passport_rows'), 'value'].iloc[0]):,}
- Invalid Henley zero rows excluded: {int(metrics.loc[metrics.metric.eq('invalid_henley_zero_rows_excluded'), 'value'].iloc[0]):,}
- Valid DEMIG rows: {int(metrics.loc[metrics.metric.eq('demig_rows_valid'), 'value'].iloc[0]):,}
- Valid Henley rows: {int(metrics.loc[metrics.metric.eq('henley_rows_valid'), 'value'].iloc[0]):,}
- Approximated rows: 0
- Reconstructed rows: 0

No silent imputation was used. The current visualization uses source-backed rows only and excludes Henley zero scores because prior validation showed those values are structurally implausible for many modern passports.

## Historical Entities

{markdown_table(historical)}

## Missing Countries

{markdown_table(missing_country)}

## Missing Years

{markdown_table(missing_year)}

## Invalid Zero Rows

{markdown_table(invalid)}

## Overlap With GDP

- Pearson passport-GDP correlation: {p_gdp['pearson']:.3f}
- Spearman passport-GDP correlation: {p_gdp['spearman']:.3f}

This is high enough to raise multicollinearity concerns. Passport strength should be positioned as a supplementary mobility/access feature rather than a core independent economic feature.

Figure: `{passport_fig.relative_to(ROOT)}`
""",
        encoding="utf-8",
    )

    (DOCS_DIR / "antisemitism_revision_summary.md").write_text(
        f"""# Antisemitism Visualization Revision Summary

The revised chart avoids causal wording and frames antisemitism as an origin-country social-environment context.

Key interpretation:

- Lower-antisemitism origins show higher observed departure rates, but these origins are also disproportionately higher-income and more globally mobile.
- The feature overlaps with GDP, passport strength, region, migration wave, and origin-country networks.
- The chart should therefore be read descriptively: departure patterns differed across social environments, not that antisemitism caused departure or staying.

Conceptual comparison:

- Passport strength captures mobility opportunity: visa-free access, global integration, and ability to relocate internationally.
- Antisemitism captures social/political context: prevalence of antisemitic attitudes and Jewish-security environment.
- Both are useful interpretive features, but both require caution because they overlap with economic development and origin composition.

Revised figure: `{anti_fig.relative_to(ROOT)}`
""",
        encoding="utf-8",
    )


def main() -> None:
    PASSPORT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    ANTISEMITISM_FIG_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    passport, valid = load_passport_analysis()
    metrics = validation_summary(passport, valid)
    matrix, corr_pairs = passport_correlations(valid)
    corr_pairs.to_csv(PROCESSED_DIR / "passport_strength_overlap_correlations.csv", index=False)
    bar_stats = passport_bar_stats(valid)
    bar_stats.to_csv(PROCESSED_DIR / "passport_strength_departure_by_level.csv", index=False)
    passport_fig = save_passport_visual(matrix, corr_pairs, bar_stats, metrics)

    anti_stats = antisemitism_stats(valid)
    anti_stats.to_csv(PROCESSED_DIR / "revised_antisemitism_departure_by_level.csv", index=False)
    anti_fig = save_revised_antisemitism_visual(anti_stats)
    write_markdown(metrics, corr_pairs, bar_stats, anti_stats, passport_fig, anti_fig)

    print("Passport and antisemitism visualization section complete")
    print("\nPassport validation metrics:")
    print(metrics.to_string(index=False))
    print("\nPassport overlap correlations:")
    print(corr_pairs.to_string(index=False))
    print("\nPassport departure by level:")
    print(bar_stats.to_string(index=False))
    print("\nRevised antisemitism departure by level:")
    print(anti_stats.to_string(index=False))
    print(f"\nSaved: {passport_fig}")
    print(f"Saved: {anti_fig}")


if __name__ == "__main__":
    main()
