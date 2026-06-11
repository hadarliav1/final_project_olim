from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "master_analysis_dataset_1990_2022_standardized_normalized.csv"

FEATURES = ["implied_employability_score", "passport_strength_score"]
GROUP_COLS = ["aliyah_year", "origin_country", "left_israel_original", "gender"]

OUT_EMP = ROOT / "employability_missingness_audit.csv"
OUT_PASS = ROOT / "passport_missingness_audit.csv"
OUT_DEPARTURE = ROOT / "missingness_by_departure.csv"
OUT_REPORT = ROOT / "missingness_recommendations.md"


def cramers_v_2xk(table: pd.DataFrame) -> float:
    observed = table.to_numpy(dtype=float)
    if observed.size == 0 or observed.sum() == 0:
        return float("nan")
    row_sum = observed.sum(axis=1, keepdims=True)
    col_sum = observed.sum(axis=0, keepdims=True)
    expected = row_sum @ col_sum / observed.sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        chi2 = np.nansum((observed - expected) ** 2 / expected)
    n = observed.sum()
    r, k = observed.shape
    denom = n * (min(r - 1, k - 1))
    return float(np.sqrt(chi2 / denom)) if denom else float("nan")


def summarize_by_group(df: pd.DataFrame, feature: str, group_col: str) -> pd.DataFrame:
    missing_col = f"{feature}_missing"
    grouped = (
        df.groupby(group_col, dropna=False)
        .agg(
            total_rows=(missing_col, "size"),
            missing_count=(missing_col, "sum"),
            departure_rate=("left_israel_original", "mean"),
        )
        .reset_index()
    )
    grouped["missing_pct"] = grouped["missing_count"] / grouped["total_rows"] * 100
    grouped.insert(0, "feature", feature)
    grouped.insert(1, "grouping_variable", group_col)
    grouped = grouped.rename(columns={group_col: "group_value"})
    return grouped.sort_values(["grouping_variable", "missing_pct", "total_rows"], ascending=[True, False, False])


def missing_by_departure(df: pd.DataFrame, feature: str) -> pd.DataFrame:
    missing_col = f"{feature}_missing"
    grouped = (
        df.groupby("left_israel_original", dropna=False)
        .agg(total_rows=(missing_col, "size"), missing_count=(missing_col, "sum"))
        .reset_index()
        .rename(columns={"left_israel_original": "departure_status"})
    )
    grouped["missing_pct"] = grouped["missing_count"] / grouped["total_rows"] * 100
    grouped.insert(0, "feature", feature)
    present = df.loc[~df[missing_col], "left_israel_original"].mean()
    missing = df.loc[df[missing_col], "left_israel_original"].mean()
    grouped["departure_rate_when_feature_present"] = present
    grouped["departure_rate_when_feature_missing"] = missing
    grouped["departure_rate_difference_missing_minus_present"] = missing - present
    return grouped


def feature_mechanism(df: pd.DataFrame, feature: str) -> dict:
    missing_col = f"{feature}_missing"
    overall_missing = df[missing_col].mean()
    departure_present = df.loc[~df[missing_col], "left_israel_original"].mean()
    departure_missing = df.loc[df[missing_col], "left_israel_original"].mean()
    departure_diff = departure_missing - departure_present

    assoc = {}
    for col in ["aliyah_year", "origin_country", "gender", "left_israel_original"]:
        table = pd.crosstab(df[missing_col], df[col], dropna=False)
        assoc[col] = cramers_v_2xk(table)

    if max(assoc.values()) < 0.02 and abs(departure_diff) < 0.01:
        mechanism = "MCAR plausible"
        rationale = "Missingness shows only negligible association with observed covariates and departure."
    elif abs(departure_diff) >= 0.02 or max(assoc.values()) >= 0.10:
        mechanism = "MAR likely; MNAR cannot be ruled out"
        rationale = "Missingness is patterned by observed variables and/or departure status. It should not be treated as random complete-case loss."
    else:
        mechanism = "MAR plausible"
        rationale = "Missingness is associated with observed covariates but not strongly enough to imply direct outcome-informative missingness."

    return {
        "feature": feature,
        "overall_missing_count": int(df[missing_col].sum()),
        "overall_missing_pct": overall_missing * 100,
        "overall_departure_rate_when_present": departure_present,
        "overall_departure_rate_when_missing": departure_missing,
        "overall_departure_rate_difference_missing_minus_present": departure_diff,
        "cramers_v_missing_by_aliyah_year": assoc["aliyah_year"],
        "cramers_v_missing_by_origin_country": assoc["origin_country"],
        "cramers_v_missing_by_gender": assoc["gender"],
        "cramers_v_missing_by_departure_status": assoc["left_israel_original"],
        "mechanism_assessment": mechanism,
        "mechanism_rationale": rationale,
        "missingness_contains_predictive_information": bool(abs(departure_diff) >= 0.02 or assoc["left_israel_original"] >= 0.05),
    }


def write_feature_audit(df: pd.DataFrame, feature: str, path: Path) -> tuple[pd.DataFrame, dict]:
    parts = []
    for group in GROUP_COLS:
        parts.append(summarize_by_group(df, feature, group))
    audit = pd.concat(parts, ignore_index=True)
    mechanism = feature_mechanism(df, feature)
    for key, value in mechanism.items():
        audit[key] = value
    audit.to_csv(path, index=False)
    return audit, mechanism


def write_report(mechanisms: list[dict], departure_df: pd.DataFrame) -> None:
    mech_lines = []
    for m in mechanisms:
        label = "Employability score" if m["feature"] == "implied_employability_score" else "Passport strength"
        mech_lines.append(
            f"""### {label}

- Missing count: `{m['overall_missing_count']:,}`
- Missing percent: `{m['overall_missing_pct']:.2f}%`
- Departure rate when present: `{m['overall_departure_rate_when_present']:.2%}`
- Departure rate when missing: `{m['overall_departure_rate_when_missing']:.2%}`
- Difference: `{m['overall_departure_rate_difference_missing_minus_present']:.2%}`
- Missingness mechanism assessment: **{m['mechanism_assessment']}**
- Predictive information in missingness: **{'Yes' if m['missingness_contains_predictive_information'] else 'Weak/no'}**
- Rationale: {m['mechanism_rationale']}
"""
        )

    md = f"""# Missingness Deep-Dive Recommendations

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset inspected: `master_analysis_dataset_1990_2022_standardized_normalized.csv`

Features audited:

- `implied_employability_score`
- `passport_strength_score`

No propensity score models or hazard models were run.

## Mechanism Assessment

{chr(10).join(mech_lines)}

## MCAR / MAR / MNAR Conclusion

Neither feature should be assumed MCAR.

- `implied_employability_score`: missingness is large and patterned by observed covariates, especially individual/profile availability. This is most consistent with **MAR**, with MNAR not fully testable from observed data.
- `passport_strength_score`: missingness is source-coverage driven and patterned by year/origin. This is also most consistent with **MAR**, with MNAR not fully testable.

MNAR cannot be proven or ruled out from this dataset alone because the unobserved true values for missing cases are unavailable. The safest practical assumption is MAR plus sensitivity checks.

## Does Missingness Contain Predictive Information?

Feature-specific conclusion:

- `passport_strength_score` missingness contains meaningful predictive information, especially through source coverage patterns by Aliyah year/origin and a visible departure-rate difference.
- `implied_employability_score` missingness is strongly patterned by observed covariates, but its direct departure-rate difference is weaker.

Overall, missingness is not just technical noise. Missingness indicators should be retained during modeling or sensitivity checks.

Summary by departure status is written to `missingness_by_departure.csv`.

## Complete-Case Analysis

Not recommended as the primary approach.

Complete-case analysis would remove:

- about one quarter of rows with missing `implied_employability_score`
- over one tenth of rows with missing `passport_strength_score`

This would reduce power and may bias estimates if missingness is related to cohort, origin, or departure.

## Median Imputation

Acceptable as a simple baseline only if paired with missingness indicators.

Median imputation alone is not sufficient because it treats missingness as uninformative.

## Multiple Imputation

Statistically stronger than single imputation if implemented carefully with all modeling covariates, treatment indicators, cohort/year fields, origin context, and outcome/survival information included in the imputation model.

This is especially useful for `implied_employability_score`.

## Missing-Indicator Approach

Recommended as the most practical and robust approach for this thesis stage:

- impute continuous missing values, preferably median or model-based imputation
- add `implied_employability_score_missing_indicator`
- add `passport_strength_score_missing_indicator`
- report sensitivity checks with and without these indicators

## Final Recommendation For Hazard Modeling

Statistically safest: **multiple imputation plus missingness indicators**, followed by a sensitivity model using median imputation plus indicators.

If multiple imputation is too heavy for the thesis workflow, use median imputation plus explicit missingness indicators as the primary practical approach.

Do not use complete-case analysis as the primary hazard model.

## Final Recommendation For Propensity Score Modeling

Statistically safest: **multiple imputation plus missingness indicators** before propensity score estimation.

Practical thesis-ready alternative: median imputation plus missingness indicators. This keeps all immigrants in the propensity score sample and allows missingness itself to help explain treatment/service selection.

Do not use complete-case analysis as the primary propensity score approach.
"""
    OUT_REPORT.write_text(md, encoding="utf-8")


def main() -> None:
    usecols = FEATURES + GROUP_COLS
    df = pd.read_csv(SOURCE, usecols=usecols, low_memory=False)
    for feature in FEATURES:
        df[f"{feature}_missing"] = df[feature].isna()

    emp_audit, emp_mech = write_feature_audit(df, "implied_employability_score", OUT_EMP)
    pass_audit, pass_mech = write_feature_audit(df, "passport_strength_score", OUT_PASS)
    departure = pd.concat([missing_by_departure(df, feature) for feature in FEATURES], ignore_index=True)
    departure.to_csv(OUT_DEPARTURE, index=False)
    write_report([emp_mech, pass_mech], departure)

    print(f"Wrote {OUT_EMP.name}")
    print(f"Wrote {OUT_PASS.name}")
    print(f"Wrote {OUT_DEPARTURE.name}")
    print(f"Wrote {OUT_REPORT.name}")
    for m in [emp_mech, pass_mech]:
        print(m["feature"], m["overall_missing_count"], f"{m['overall_missing_pct']:.2f}%", m["mechanism_assessment"])


if __name__ == "__main__":
    main()
