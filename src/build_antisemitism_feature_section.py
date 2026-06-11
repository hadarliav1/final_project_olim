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
ANTISEMITISM_PATH = ROOT / "data/features/antisemitism_pre_aliyah.csv"
GDP_PATH = ROOT / "data/features/gdp_pre_aliyah_features_harmonized.csv"
GDP_GAP_PATH = ROOT / "data/features/gdp_gap_features_harmonized.csv"
OUT_DIR = ROOT / "outputs/figures/pre_aliyah_antisemitism"
PROCESSED = ROOT / "data/processed"
DOC = ROOT / "docs/antisemitism_feature_section_summary.md"

TEXT = "#303030"
GRID = "#E6E8E6"
LOW = "#7FA6BE"
MED = "#C7A667"
HIGH = "#A05A52"
BASELINE = "#666666"

GROUPS = ["Low antisemitism", "Medium antisemitism", "High antisemitism"]


def antisemitism_group(score: pd.Series) -> pd.Categorical:
    labels = np.select(
        [score.lt(20), score.ge(20) & score.lt(35), score.ge(35)],
        GROUPS,
        default=pd.NA,
    )
    return pd.Categorical(labels, GROUPS, ordered=True)


def fmt_money(value: float) -> str:
    return f"${value / 1000:.1f}k"


def load_data() -> pd.DataFrame:
    anti = pd.read_csv(ANTISEMITISM_PATH, low_memory=False)
    if anti["immigrant_id"].duplicated().any():
        raise ValueError("Duplicate immigrant_id values found in antisemitism feature.")
    scored = anti.loc[~anti["missing_flag"], "antisemitism_score"]
    invalid = scored[~scored.between(0, 100)]
    if len(invalid):
        raise ValueError(f"Invalid antisemitism scores outside 0-100: {len(invalid)}")

    gdp = pd.read_csv(
        GDP_PATH,
        usecols=["immigrant_id", "final_origin_gdp_per_capita_ppp"],
        low_memory=False,
    )
    gap = pd.read_csv(
        GDP_GAP_PATH,
        usecols=["immigrant_id", "gdp_gap_ratio", "gdp_gap_absolute"],
        low_memory=False,
    )
    df = anti.merge(gdp, on="immigrant_id", how="left", validate="one_to_one")
    df = df.merge(gap, on="immigrant_id", how="left", validate="one_to_one")
    df["antisemitism_group"] = antisemitism_group(df["antisemitism_score"])
    return df


def validation(df: pd.DataFrame) -> pd.DataFrame:
    report = pd.DataFrame(
        [
            {"metric": "total_rows", "value": len(df)},
            {"metric": "covered_rows", "value": int((~df["missing_flag"]).sum())},
            {"metric": "missing_rows", "value": int(df["missing_flag"].sum())},
            {"metric": "direct_source_rows", "value": int(df["reconstruction_method"].eq("direct_country_score").sum())},
            {"metric": "approximated_rows", "value": int(df["approximation_flag"].sum())},
            {"metric": "coverage_percentage", "value": float((~df["missing_flag"]).mean() * 100)},
            {"metric": "duplicate_immigrant_ids", "value": int(df["immigrant_id"].duplicated().sum())},
            {
                "metric": "invalid_score_rows",
                "value": int((~df["missing_flag"] & ~df["antisemitism_score"].between(0, 100)).sum()),
            },
        ]
    )
    report.to_csv(PROCESSED / "antisemitism_feature_section_validation.csv", index=False)
    return report


def group_summary(df: pd.DataFrame) -> pd.DataFrame:
    valid = df.loc[~df["missing_flag"]].copy()
    summary = (
        valid.groupby("antisemitism_group", observed=True)
        .agg(
            rows=("immigrant_id", "size"),
            leavers=("left_israel", "sum"),
            median_score=("antisemitism_score", "median"),
            min_score=("antisemitism_score", "min"),
            max_score=("antisemitism_score", "max"),
            median_gdp=("final_origin_gdp_per_capita_ppp", "median"),
            median_gdp_gap_ratio=("gdp_gap_ratio", "median"),
        )
        .reindex(GROUPS)
        .reset_index()
    )
    summary["departure_rate"] = summary["leavers"] / summary["rows"]
    summary.to_csv(PROCESSED / "antisemitism_feature_section_group_summary.csv", index=False)
    return summary


def correlations(df: pd.DataFrame) -> pd.DataFrame:
    valid = df.loc[~df["missing_flag"]].copy()
    rows = []
    for label, col in [
        ("GDP per capita PPP", "final_origin_gdp_per_capita_ppp"),
        ("GDP-gap ratio", "gdp_gap_ratio"),
        ("GDP-gap absolute", "gdp_gap_absolute"),
    ]:
        sub = valid[["antisemitism_score", col]].replace([np.inf, -np.inf], np.nan).dropna()
        rows.append(
            {
                "comparison": f"Antisemitism vs {label}",
                "rows": len(sub),
                "pearson": sub["antisemitism_score"].corr(sub[col], method="pearson"),
                "spearman": sub["antisemitism_score"].corr(sub[col], method="spearman"),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "antisemitism_feature_section_correlations.csv", index=False)
    return out


def save_departure_chart(summary: pd.DataFrame) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    colors = [LOW, MED, HIGH]
    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    x = np.arange(len(summary))
    ax.bar(x, summary["departure_rate"], color=colors, width=0.62)
    overall = summary["leavers"].sum() / summary["rows"].sum()
    ax.axhline(overall, color=BASELINE, linestyle=(0, (4, 4)), linewidth=1.1)
    ax.text(2.42, overall + 0.004, f"Overall: {overall:.1%}", ha="right", va="bottom", color="#555555", fontsize=9.5)
    ax.set_title("Departure Rates by Origin-Country Antisemitism Environment", loc="left", fontsize=16, fontweight="bold", pad=28)
    ax.text(
        0,
        1.035,
        "Descriptive comparison of origin-country antisemitic-attitude environments; association only.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10.5,
        color="#555555",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(["Low\n(<20%)", "Medium\n(20%-34%)", "High\n(35%+)"])
    ax.set_ylabel("Departure rate")
    ax.set_xlabel("Antisemitism environment level")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(0, max(0.34, summary["departure_rate"].max() + 0.06))
    for idx, row in summary.iterrows():
        ax.text(idx, row["departure_rate"] + 0.008, f"{row['departure_rate']:.1%}", ha="center", va="bottom", fontsize=15, fontweight="bold", color=TEXT)
        ax.text(idx, row["departure_rate"] + 0.035, f"n={int(row['rows']):,}", ha="center", va="bottom", fontsize=9, color="#666666")
    ax.text(
        0.52,
        0.82,
        "Highest observed departure rates\nwere in lower-antisemitism origins.",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=10,
        color="#4A4A4A",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#D7DDD8"),
    )
    fig.text(0.985, 0.025, "Association only; not causal inference.", ha="right", va="bottom", fontsize=9, color="#666666")
    fig.tight_layout(rect=[0.02, 0.06, 0.98, 0.94])
    out = OUT_DIR / "antisemitism_departure_rates_final.png"
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def save_gdp_overlap_chart(summary: pd.DataFrame) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    colors = [LOW, MED, HIGH]
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    x = np.arange(len(summary))
    ax.bar(x, summary["median_gdp"], color=colors, width=0.62)
    ax.set_title("Antisemitism Environment Strongly Overlaps With Economic Development", loc="left", fontsize=16, fontweight="bold", pad=28)
    ax.text(
        0,
        1.035,
        "Median origin GDP by antisemitism-environment group.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10.5,
        color="#555555",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(["Low\n(<20%)", "Medium\n(20%-34%)", "High\n(35%+)"])
    ax.set_ylabel("Median origin GDP per capita PPP")
    ax.set_xlabel("Antisemitism environment level")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1000:.0f}k"))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(0, summary["median_gdp"].max() * 1.25)
    for idx, row in summary.iterrows():
        ax.text(idx, row["median_gdp"] + summary["median_gdp"].max() * 0.025, fmt_money(row["median_gdp"]), ha="center", va="bottom", fontsize=15, fontweight="bold", color=TEXT)
        ax.text(idx, row["median_gdp"] + summary["median_gdp"].max() * 0.095, f"median GDP-gap ratio {row['median_gdp_gap_ratio']:.2f}", ha="center", va="bottom", fontsize=9, color="#666666")
    ax.text(
        0.50,
        0.82,
        "Lower-antisemitism origins are also\nmuch wealthier and closer to Israel economically.",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=10,
        color="#4A4A4A",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#D7DDD8"),
    )
    fig.text(0.985, 0.025, "Descriptive country-context feature.", ha="right", va="bottom", fontsize=9, color="#666666")
    fig.tight_layout(rect=[0.02, 0.06, 0.98, 0.94])
    out = OUT_DIR / "antisemitism_gdp_overlap_final.png"
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def markdown_table(df: pd.DataFrame) -> str:
    disp = df.copy()
    for col in disp.columns:
        if pd.api.types.is_float_dtype(disp[col]):
            disp[col] = disp[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
        else:
            disp[col] = disp[col].map(lambda x: "" if pd.isna(x) else str(x))
    header = "| " + " | ".join(disp.columns) + " |"
    sep = "| " + " | ".join(["---"] * len(disp.columns)) + " |"
    rows = ["| " + " | ".join(row) + " |" for row in disp.astype(str).to_numpy()]
    return "\n".join([header, sep, *rows])


def write_summary(
    validation_report: pd.DataFrame,
    summary: pd.DataFrame,
    corr: pd.DataFrame,
    departure_fig: Path,
    gdp_fig: Path,
) -> None:
    cov = validation_report.loc[validation_report["metric"].eq("coverage_percentage"), "value"].iloc[0]
    gdp_corr = corr.loc[corr["comparison"].eq("Antisemitism vs GDP per capita PPP")].iloc[0]
    gap_corr = corr.loc[corr["comparison"].eq("Antisemitism vs GDP-gap ratio")].iloc[0]
    low_rate = summary.loc[summary["antisemitism_group"].eq("Low antisemitism"), "departure_rate"].iloc[0]
    high_rate = summary.loc[summary["antisemitism_group"].eq("High antisemitism"), "departure_rate"].iloc[0]
    low_gdp = summary.loc[summary["antisemitism_group"].eq("Low antisemitism"), "median_gdp"].iloc[0]
    high_gdp = summary.loc[summary["antisemitism_group"].eq("High antisemitism"), "median_gdp"].iloc[0]
    DOC.write_text(
        f"""# Antisemitism Environment Feature Section

## Validation

{markdown_table(validation_report)}

Validation passed: no duplicate immigrant IDs and no antisemitism scores outside the valid 0-100 range.

## Group Summary

{markdown_table(summary)}

## Correlation With GDP Features

{markdown_table(corr)}

## Interpretation

This feature is descriptive and contextual. It should not be interpreted as evidence that antisemitism causes departure behavior.

Measured results:

- Coverage is {cov:.2f}%.
- Lower-antisemitism origins have the highest departure rate: {low_rate:.1%}.
- Higher-antisemitism origins have a lower departure rate: {high_rate:.1%}.
- Antisemitism score is negatively correlated with GDP: Pearson {gdp_corr['pearson']:.3f}, Spearman {gdp_corr['spearman']:.3f}.
- Antisemitism score is negatively correlated with GDP-gap ratio: Pearson {gap_corr['pearson']:.3f}, Spearman {gap_corr['spearman']:.3f}.
- Median GDP is much higher in low-antisemitism origins ({fmt_money(low_gdp)}) than in high-antisemitism origins ({fmt_money(high_gdp)}).

Assessment:

The antisemitism feature appears strongly confounded with country-development differences. It captures a broader origin-country social and development context rather than a clean independent antisemitism exposure. It may add some non-economic contextual meaning, but the measured outcome pattern is largely aligned with wealthier, more globally mobile origin countries showing higher departure rates.

## Final Conclusion

Recommendation: **B. Supplementary contextual feature.**

Rationale:

- Not core: the outcome pattern is heavily confounded by GDP and GDP-gap.
- Not removed: the feature has excellent coverage and captures a social/political origin-country dimension not directly represented by GDP.
- Best use: contextual interpretation only, with explicit caution that it is descriptive and not causal.

Figures:

- `{departure_fig.relative_to(ROOT)}`
- `{gdp_fig.relative_to(ROOT)}`
""",
        encoding="utf-8",
    )


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = load_data()
    validation_report = validation(df)
    summary = group_summary(df)
    corr = correlations(df)
    departure_fig = save_departure_chart(summary)
    gdp_fig = save_gdp_overlap_chart(summary)
    write_summary(validation_report, summary, corr, departure_fig, gdp_fig)
    print("Antisemitism feature section complete")
    print("\nValidation:")
    print(validation_report.to_string(index=False))
    print("\nGroup summary:")
    print(summary.to_string(index=False))
    print("\nCorrelations:")
    print(corr.to_string(index=False))
    print(f"\nSaved {departure_fig}")
    print(f"Saved {gdp_fig}")
    print(f"Saved {DOC}")


if __name__ == "__main__":
    main()
