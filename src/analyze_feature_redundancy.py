from __future__ import annotations

import math
import re
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "master_analysis_dataset_1990_2022_standardized.csv"
FEATURE_DICT = ROOT / "master_feature_dictionary.csv"

OUT_INVENTORY = ROOT / "feature_inventory_for_modeling.csv"
OUT_MISSINGNESS = ROOT / "feature_missingness_summary.csv"
OUT_PEARSON = ROOT / "pearson_correlation_matrix.csv"
OUT_SPEARMAN = ROOT / "spearman_correlation_matrix.csv"
OUT_HIGH_CORR = ROOT / "high_correlation_pairs.csv"
OUT_VIF = ROOT / "vif_analysis.csv"
OUT_CLUSTERS = ROOT / "feature_clusters.csv"
OUT_REDUNDANCY = ROOT / "feature_redundancy_assessment.md"
OUT_FINAL_SET = ROOT / "final_modeling_feature_set.md"
FIG_DIR = ROOT / "outputs" / "figures" / "feature_redundancy"

ID_FIELDS = {"immigrant_id"}
OUTCOME_VARIABLES = {"left_israel_original", "original_leave_year", "leave_year"}
ADMINISTRATIVE_VARIABLES = {
    "source_file",
    "original_aliyah_year",
    "origin_country_code",
    "origin_country",
    "profession_code",
    "profession_description",
    "course_without_voucher_code",
    "course_without_voucher_description",
    "voucher_course_code",
    "voucher_course_description",
    "gdp_source_flag",
    "gdp_gap_source_flag",
    "source_consistency_status",
    "jewish_community_source",
    "jewish_community_source_flag",
    "passport_strength_source",
    "passport_source_flag",
    "antisemitism_source",
    "antisemitism_source_flag",
}

PRE_ALIYAH_FEATURES = {
    "gdp_origin_ppp",
    "gdp_missing_flag",
    "gdp_gap_ratio",
    "gdp_gap_absolute",
    "gdp_gap_missing_flag",
    "jewish_population_size",
    "jewish_population_log",
    "jewish_community_missing_flag",
    "jewish_community_approximation_flag",
    "passport_strength_score",
    "passport_strength_missing_flag",
    "antisemitism_score",
    "antisemitism_missing_flag",
    "antisemitism_approximation_flag",
}

TREATMENT_VARIABLES = {
    "used_courses_without_vouchers_original",
    "used_employment_promotion_original",
    "used_employment_center_referral_original",
    "used_voucher_request_original",
    "used_supplementary_courses_aid_original",
    "used_income_guarantee_original",
    "used_artist_aid_original",
    "used_advanced_hebrew_original",
    "used_entrepreneurship_request_original",
    "used_student_authority_original",
    "used_voucher_less_courses",
    "used_employment_promotion",
    "used_employment_center_referral",
    "used_voucher_request",
    "used_supplementary_courses_aid",
    "used_income_guarantee",
    "used_artist_aid",
    "used_advanced_hebrew",
    "used_entrepreneurship_request",
    "used_student_authority",
}

POST_ALIYAH_FEATURE_PREFIXES = (
    "inflation_",
    "unemployment_",
    "avg_inflation_",
    "avg_unemployment_",
    "macro_window_",
    "age_at_aliyah",
    "profession_bucket",
    "emp_weight_",
    "implied_employability_score",
    "num_services_used",
    "n_services_scored",
    "mean_service_typicality",
    "typicality_",
    "courses_without_vouchers_assistance_year",
    "employment_promotion_last_year",
    "employment_center_latest_assistance_year",
    "voucher_request_last_year",
    "supplementary_courses_aid_year",
    "income_guarantee_assistance_year",
    "artist_aid_latest_execution_year",
    "advanced_hebrew_execution_year",
    "entrepreneurship_request_last_year",
    "student_authority_last_assistance_year",
    "aliyah_year",
    "birth_year",
    "gender",
    "family_type",
)

ORIGINAL_SERVICE_YEAR_FIELDS = {
    "courses_without_vouchers_assistance_year",
    "employment_promotion_last_year",
    "employment_center_latest_assistance_year",
    "voucher_request_last_year",
    "supplementary_courses_aid_year",
    "income_guarantee_assistance_year",
    "artist_aid_latest_execution_year",
    "advanced_hebrew_execution_year",
    "entrepreneurship_request_last_year",
    "student_authority_last_assistance_year",
}

CORE_PSM_FEATURES = [
    "aliyah_year",
    "age_at_aliyah",
    "gender",
    "family_type",
    "profession_bucket",
    "implied_employability_score",
    "gdp_gap_ratio",
    "jewish_population_log",
    "passport_strength_score",
    "antisemitism_score",
    "inflation_pct_at_aliyah",
    "unemployment_pct_at_aliyah",
]

CORE_HAZARD_FEATURES = [
    "aliyah_year",
    "age_at_aliyah",
    "gender",
    "family_type",
    "profession_bucket",
    "implied_employability_score",
    "gdp_gap_ratio",
    "jewish_population_log",
    "passport_strength_score",
    "antisemitism_score",
    "inflation_pct_at_aliyah",
    "unemployment_pct_at_aliyah",
    "num_services_used",
    "mean_service_typicality_filled",
    "used_voucher_less_courses",
    "used_employment_promotion",
    "used_employment_center_referral",
    "used_voucher_request",
    "used_supplementary_courses_aid",
    "used_income_guarantee",
    "used_artist_aid",
    "used_advanced_hebrew",
    "used_entrepreneurship_request",
    "used_student_authority",
]


def slug_label(name: str, max_len: int = 28) -> str:
    return name if len(name) <= max_len else name[: max_len - 1] + "."


def feature_category(col: str) -> str:
    if col in ID_FIELDS:
        return "ID fields"
    if col in OUTCOME_VARIABLES:
        return "Outcome variables"
    if col in TREATMENT_VARIABLES:
        return "Treatment variables"
    if col in ADMINISTRATIVE_VARIABLES:
        return "Administrative variables"
    if col in PRE_ALIYAH_FEATURES:
        return "Pre-Aliyah features"
    if col.startswith(POST_ALIYAH_FEATURE_PREFIXES):
        return "Post-Aliyah features"
    if col.endswith("_missing_flag") or col.endswith("_approximation_flag"):
        return "Pre-Aliyah features"
    return "Administrative variables"


def conceptual_cluster(col: str) -> tuple[str, str]:
    if col in ID_FIELDS:
        return "Identifier", "Unique row identifier; not a modeling feature."
    if col in OUTCOME_VARIABLES:
        return "Outcome", "Departure timing/status outcome construct."
    if col in ADMINISTRATIVE_VARIABLES or col.endswith("_source_flag") or col.endswith("_source"):
        return "Administrative", "Codes, labels, source flags, or provenance metadata."
    if col in {"birth_year", "age_at_aliyah", "gender", "family_type", "profession_bucket"} or col.startswith("emp_weight_") or col == "implied_employability_score":
        return "Demographic", "Individual demographic, household, profession, and employability construct."
    if "gdp" in col or "inflation" in col or "unemployment" in col or "macro_window" in col:
        return "Economic", "Origin or Israel macroeconomic context."
    if "passport" in col:
        return "Mobility", "Mobility and passport-strength construct."
    if "jewish" in col:
        return "Community", "Origin-country Jewish community size/context."
    if "antisemitism" in col:
        return "Social Risk", "Origin-country antisemitism environment construct."
    if col in TREATMENT_VARIABLES:
        return "Services", "Post-Aliyah service-use treatment construct."
    if "typicality" in col or col in ORIGINAL_SERVICE_YEAR_FIELDS or "services" in col:
        return "Integration", "Service timing/intensity and integration-support construct."
    if col == "aliyah_year":
        return "Temporal", "Cohort timing construct."
    return "Administrative", "Not part of the primary explanatory construct set."


def read_data() -> pd.DataFrame:
    return pd.read_csv(DATASET, low_memory=False)


def numeric_columns(df: pd.DataFrame) -> list[str]:
    cols = []
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]) or pd.api.types.is_bool_dtype(df[col]):
            if df[col].nunique(dropna=True) > 1:
                cols.append(col)
    return cols


def missingness_summary(df: pd.DataFrame, inventory: pd.DataFrame) -> pd.DataFrame:
    rows = []
    total = len(df)
    inv_map = inventory.set_index("feature_name")["feature_group"].to_dict()
    for col in df.columns:
        missing = int(df[col].isna().sum())
        rows.append(
            {
                "feature_name": col,
                "feature_group": inv_map[col],
                "non_missing_count": total - missing,
                "missing_count": missing,
                "missing_pct": missing / total * 100,
                "unique_values": int(df[col].nunique(dropna=True)),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT_MISSINGNESS, index=False)
    return out


def build_inventory(df: pd.DataFrame) -> pd.DataFrame:
    dictionary = pd.read_csv(FEATURE_DICT) if FEATURE_DICT.exists() else pd.DataFrame()
    desc = dictionary.set_index("feature_name")["description"].to_dict() if not dictionary.empty else {}
    source = dictionary.set_index("feature_name")["source"].to_dict() if not dictionary.empty else {}
    rows = []
    for col in df.columns:
        cluster, cluster_note = conceptual_cluster(col)
        rows.append(
            {
                "feature_name": col,
                "feature_group": feature_category(col),
                "conceptual_cluster": cluster,
                "data_type": str(df[col].dtype),
                "description": desc.get(col, ""),
                "source": source.get(col, ""),
                "modeling_role_note": cluster_note,
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT_INVENTORY, index=False)
    return out


def high_corr_pairs(corr: pd.DataFrame, method: str) -> list[dict]:
    rows = []
    cols = list(corr.columns)
    for i, left in enumerate(cols):
        for right in cols[i + 1 :]:
            val = corr.at[left, right]
            if pd.isna(val) or abs(val) < 0.70:
                continue
            if abs(val) >= 0.95:
                interpretation = "Near-duplicate or deterministic construct overlap; do not include both without a strong design reason."
            elif abs(val) >= 0.85:
                interpretation = "Very high redundancy; prefer the clearer/theoretically primary feature."
            else:
                interpretation = "High association; keep both only if they represent distinct thesis constructs."
            rows.append(
                {
                    "method": method,
                    "feature_1": left,
                    "feature_2": right,
                    "correlation": val,
                    "abs_correlation_threshold": ">=0.85" if abs(val) >= 0.85 else ">=0.70",
                    "interpretation": interpretation,
                }
            )
    return rows


def candidate_vif_features(inventory: pd.DataFrame, numeric: list[str]) -> list[str]:
    excluded = ID_FIELDS | OUTCOME_VARIABLES | ADMINISTRATIVE_VARIABLES | ORIGINAL_SERVICE_YEAR_FIELDS
    excluded.update(
        {
            "birth_year",
            "original_aliyah_year",
            "macro_window_end_year",
            "n_services_scored",
            "mean_service_typicality",
        }
    )
    allowed_groups = {"Pre-Aliyah features", "Post-Aliyah features", "Treatment variables"}
    inv = inventory.set_index("feature_name")["feature_group"].to_dict()
    return [c for c in numeric if c not in excluded and inv.get(c) in allowed_groups]


def vif_analysis(df: pd.DataFrame, candidates: list[str], high_corr: pd.DataFrame) -> pd.DataFrame:
    x = df[candidates].copy()
    for col in x.columns:
        if pd.api.types.is_bool_dtype(x[col]):
            x[col] = x[col].astype(float)
    x = x.apply(pd.to_numeric, errors="coerce")
    usable = [c for c in x.columns if x[c].nunique(dropna=True) > 1]
    x = x[usable]
    x = x.fillna(x.median(numeric_only=True))
    corr = x.corr(method="pearson").fillna(0)

    rows = []
    try:
        inv_corr = np.linalg.inv(corr.to_numpy())
        singular = False
    except np.linalg.LinAlgError:
        inv_corr = np.linalg.pinv(corr.to_numpy())
        singular = True

    for col, vif in zip(corr.columns, np.diag(inv_corr)):
        if not np.isfinite(vif):
            vif_value = math.inf
        else:
            vif_value = float(max(vif, 0))
        max_abs_corr = high_corr.loc[
            (high_corr["feature_1"].eq(col) | high_corr["feature_2"].eq(col))
            & high_corr["method"].eq("pearson"),
            "correlation",
        ].abs()
        rows.append(
            {
                "feature_name": col,
                "vif": vif_value,
                "vif_flag": ">10" if vif_value > 10 else ">5" if vif_value > 5 else "ok",
                "max_abs_pairwise_pearson_flag": float(max_abs_corr.max()) if len(max_abs_corr) else 0.0,
                "calculation_note": "Correlation-matrix VIF with median imputation; pseudoinverse used because candidate matrix was singular." if singular else "Correlation-matrix VIF with median imputation.",
            }
        )
    out = pd.DataFrame(rows).sort_values(["vif", "max_abs_pairwise_pearson_flag"], ascending=False)
    out.to_csv(OUT_VIF, index=False)
    return out


def redundancy_decisions(
    inventory: pd.DataFrame,
    missing: pd.DataFrame,
    high_corr: pd.DataFrame,
    vif: pd.DataFrame,
) -> pd.DataFrame:
    miss = missing.set_index("feature_name").to_dict("index")
    inv = inventory.set_index("feature_name").to_dict("index")
    vif_map = vif.set_index("feature_name")["vif"].to_dict() if not vif.empty else {}
    high_map = defaultdict_like()
    for row in high_corr.itertuples(index=False):
        high_map[row.feature_1].append((row.feature_2, row.method, row.correlation))
        high_map[row.feature_2].append((row.feature_1, row.method, row.correlation))

    rows = []
    for feature, meta in inv.items():
        group = meta["feature_group"]
        cluster = meta["conceptual_cluster"]
        miss_pct = miss[feature]["missing_pct"]
        vif_value = vif_map.get(feature, np.nan)
        high_peers = high_map.get(feature, [])
        peer_names = sorted({peer for peer, _, _ in high_peers})

        decision = "KEEP"
        reason = []
        if group in {"ID fields", "Outcome variables", "Administrative variables"}:
            decision = "REMOVE_FROM_MODELING"
            reason.append("Not an explanatory modeling feature.")
        elif feature in ORIGINAL_SERVICE_YEAR_FIELDS or feature.endswith("_original"):
            decision = "SUPPLEMENTARY"
            reason.append("Original administrative/service timing field; useful for audit/description but not primary modeling.")
        elif feature.endswith("_missing_flag") or feature.endswith("_approximation_flag"):
            decision = "SUPPLEMENTARY"
            reason.append("Missingness/provenance indicator; use in sensitivity checks rather than core models.")
        elif feature in {
            "gdp_origin_ppp",
            "gdp_gap_absolute",
            "jewish_population_size",
            "mean_service_typicality",
            "n_services_scored",
            "macro_window_end_year",
            "birth_year",
        }:
            decision = "REMOVE_FROM_MODELING"
            reason.append("Redundant with clearer transformed or aligned construct.")
        elif feature in {"avg_inflation_pct_first5yr", "avg_unemployment_pct_first5yr", "inflation_pct_at_window_end", "unemployment_pct_at_window_end", "inflation_trend_improving", "unemployment_trend_improving"}:
            decision = "KEEP_WITH_CAUTION"
            reason.append("Potentially post-treatment/follow-up-window macro construct; reserve for hazard sensitivity models.")
        elif miss_pct > 20:
            decision = "KEEP_WITH_CAUTION" if cluster in {"Mobility", "Integration"} else "SUPPLEMENTARY"
            reason.append(f"Coverage concern: {miss_pct:.1f}% missing.")
        elif np.isfinite(vif_value) and vif_value > 10:
            decision = "KEEP_WITH_CAUTION"
            reason.append(f"High multicollinearity diagnostic: VIF {vif_value:.2f}.")
        elif len(peer_names) > 0:
            decision = "KEEP_WITH_CAUTION"
            reason.append("High pairwise correlation with: " + ", ".join(peer_names[:5]) + ("..." if len(peer_names) > 5 else ""))
        else:
            reason.append("Adequate coverage and no severe redundancy flag.")

        if feature in {"gdp_gap_ratio", "jewish_population_log", "passport_strength_score", "antisemitism_score", "age_at_aliyah", "gender", "family_type", "profession_bucket", "implied_employability_score", "num_services_used", "mean_service_typicality_filled"}:
            if decision == "REMOVE_FROM_MODELING":
                decision = "KEEP_WITH_CAUTION"
            reason.append("Core thesis construct or important confounder/treatment descriptor.")

        rows.append(
            {
                "feature_name": feature,
                "feature_group": group,
                "conceptual_cluster": cluster,
                "redundancy_decision": decision,
                "missing_pct": miss_pct,
                "vif": vif_value,
                "high_correlation_peers": "; ".join(peer_names),
                "justification": " ".join(reason),
            }
        )
    return pd.DataFrame(rows)


def defaultdict_like():
    from collections import defaultdict

    return defaultdict(list)


def build_clusters(inventory: pd.DataFrame, decisions: pd.DataFrame) -> pd.DataFrame:
    dec = decisions.set_index("feature_name")["redundancy_decision"].to_dict()
    rows = []
    for row in inventory.itertuples(index=False):
        rows.append(
            {
                "feature_name": row.feature_name,
                "conceptual_cluster": row.conceptual_cluster,
                "feature_group": row.feature_group,
                "similar_construct_group": similar_construct_group(row.feature_name, row.conceptual_cluster),
                "modeling_decision": dec.get(row.feature_name, ""),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT_CLUSTERS, index=False)
    return out


def similar_construct_group(feature: str, cluster: str) -> str:
    if "gdp_gap" in feature or feature == "gdp_origin_ppp":
        return "origin_economic_level_relative_to_israel"
    if "inflation" in feature:
        return "israel_inflation_context"
    if "unemployment" in feature:
        return "israel_unemployment_context"
    if "jewish_population" in feature or "jewish_community" in feature:
        return "origin_jewish_community_size"
    if "passport" in feature:
        return "origin_mobility"
    if "antisemitism" in feature:
        return "origin_antisemitism_environment"
    if feature.startswith("used_"):
        return "service_use_indicators"
    if "typicality" in feature:
        return "service_timing_typicality"
    if feature in {"num_services_used", "n_services_scored"}:
        return "service_intensity"
    if feature.startswith("emp_weight_") or feature == "implied_employability_score":
        return "employability"
    if cluster == "Demographic":
        return "baseline_demographics"
    return cluster.lower().replace(" ", "_")


def plot_heatmap(corr: pd.DataFrame, path: Path, title: str) -> None:
    plt.figure(figsize=(18, 15))
    im = plt.imshow(corr, cmap="vlag" if False else "coolwarm", vmin=-1, vmax=1, aspect="auto")
    plt.colorbar(im, fraction=0.025, pad=0.02)
    labels = [slug_label(c, 24) for c in corr.columns]
    plt.xticks(range(len(labels)), labels, rotation=90, fontsize=6)
    plt.yticks(range(len(labels)), labels, fontsize=6)
    plt.title(title, fontsize=16, pad=16)
    plt.tight_layout()
    plt.savefig(path, dpi=240)
    plt.close()


def plot_vif(vif: pd.DataFrame, path: Path) -> None:
    top = vif.replace([np.inf, -np.inf], np.nan).dropna(subset=["vif"]).head(30).iloc[::-1]
    plt.figure(figsize=(12, 9))
    colors = ["#b23a48" if v > 10 else "#d99058" if v > 5 else "#3b7a57" for v in top["vif"]]
    plt.barh([slug_label(x, 34) for x in top["feature_name"]], top["vif"], color=colors)
    plt.axvline(5, color="#d99058", linestyle="--", linewidth=1)
    plt.axvline(10, color="#b23a48", linestyle="--", linewidth=1)
    plt.xlabel("Variance Inflation Factor")
    plt.title("Top VIF Diagnostics for Candidate Explanatory Features")
    plt.tight_layout()
    plt.savefig(path, dpi=240)
    plt.close()


def plot_clusters(clusters: pd.DataFrame, path: Path) -> None:
    counts = (
        clusters.groupby(["conceptual_cluster", "modeling_decision"])
        .size()
        .unstack(fill_value=0)
        .sort_index()
    )
    order = ["KEEP", "KEEP_WITH_CAUTION", "SUPPLEMENTARY", "REMOVE_FROM_MODELING"]
    for col in order:
        if col not in counts:
            counts[col] = 0
    counts = counts[order]
    ax = counts.plot(kind="bar", stacked=True, figsize=(12, 7), color=["#3b7a57", "#d99058", "#6f88a8", "#b23a48"])
    ax.set_ylabel("Feature count")
    ax.set_xlabel("")
    ax.set_title("Feature Clusters by Modeling Decision")
    ax.legend(title="Decision", fontsize=8)
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(path, dpi=240)
    plt.close()


def write_reports(
    inventory: pd.DataFrame,
    missing: pd.DataFrame,
    high_corr: pd.DataFrame,
    vif: pd.DataFrame,
    decisions: pd.DataFrame,
    clusters: pd.DataFrame,
) -> None:
    high85 = high_corr[high_corr["correlation"].abs() >= 0.85]
    high70 = high_corr[high_corr["correlation"].abs() >= 0.70]
    remove = decisions[decisions["redundancy_decision"] == "REMOVE_FROM_MODELING"]
    keep = decisions[decisions["redundancy_decision"] == "KEEP"]
    caution = decisions[decisions["redundancy_decision"] == "KEEP_WITH_CAUTION"]
    supp = decisions[decisions["redundancy_decision"] == "SUPPLEMENTARY"]

    top_pairs = high_corr.assign(abs_corr=high_corr["correlation"].abs()).sort_values("abs_corr", ascending=False).head(20)
    top_vif = vif.sort_values("vif", ascending=False).head(20)

    redundancy_md = f"""# Feature Redundancy Assessment

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset: `{DATASET.name}`

No propensity score models or hazard models were run.

## Feature Space Summary

- Total columns reviewed: `{len(inventory):,}`
- Numeric nonconstant columns in correlation matrices: `{pd.read_csv(OUT_PEARSON, index_col=0).shape[0]:,}`
- High-correlation pairs with `|r| >= 0.70`: `{len(high70):,}`
- High-correlation pairs with `|r| >= 0.85`: `{len(high85):,}`
- Candidate features with VIF `> 5`: `{int((vif['vif'] > 5).sum()):,}`
- Candidate features with VIF `> 10`: `{int((vif['vif'] > 10).sum()):,}`

## Redundancy Decisions

| Decision | Count |
| --- | ---: |
| KEEP | {len(keep):,} |
| KEEP_WITH_CAUTION | {len(caution):,} |
| SUPPLEMENTARY | {len(supp):,} |
| REMOVE_FROM_MODELING | {len(remove):,} |

## Most Important Redundancy Findings

{chr(10).join(f"- `{r.feature_1}` and `{r.feature_2}`: {r.method} r = {r.correlation:.3f}. {r.interpretation}" for r in top_pairs.itertuples(index=False))}

## Top VIF Diagnostics

{chr(10).join(f"- `{r.feature_name}`: VIF = {r.vif:.2f}, flag `{r.vif_flag}`" for r in top_vif.itertuples(index=False))}

## Features Recommended For Removal From Modeling

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in remove.itertuples(index=False)) or "- None"}

## Features To Keep With Caution

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in caution.itertuples(index=False)) or "- None"}

## Supplementary Features

These should remain available for audits, descriptive tables, and sensitivity checks, but are not recommended as core explanatory variables.

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in supp.itertuples(index=False)) or "- None"}

## Executive Summary

1. Redundant features: GDP level/gap variants, raw/log Jewish community size variants, original vs standardized service flags, service count variants, and multiple Israel macro-window variants show the strongest redundancy.
2. Unique information: `gdp_gap_ratio`, `jewish_population_log`, `passport_strength_score`, `antisemitism_score`, baseline demographics, employability score, service-use indicators, and `mean_service_typicality_filled` provide distinct thesis-relevant constructs.
3. Features to remove: administrative/source fields, outcome fields when modeling predictors, duplicate original year/code/description fields, and redundant raw construct variants listed above.
4. Features that should definitely remain: core pre-Aliyah context features, baseline demographics, employability score, and the standardized post-Aliyah service-use variables.
5. Final thesis feature set: use the recommendations in `{OUT_FINAL_SET.name}`.
"""
    OUT_REDUNDANCY.write_text(redundancy_md)

    psm = decisions[decisions["feature_name"].isin(CORE_PSM_FEATURES)].copy()
    hazard = decisions[decisions["feature_name"].isin(CORE_HAZARD_FEATURES)].copy()

    final_md = f"""# Final Modeling Feature Set

Generated: {datetime.now().isoformat(timespec="seconds")}

Dataset: `{DATASET.name}`

This recommendation is for downstream modeling only. No propensity score or hazard models were run in this phase.

## A. Recommended Features For Propensity Score Modeling

Purpose: estimate treatment/service-selection propensity from baseline and pre-treatment covariates.

{chr(10).join(f"- `{r.feature_name}`: {r.conceptual_cluster}; {r.justification}" for r in psm.itertuples(index=False))}

Do not include outcome variables, leave years, post-treatment service intensity, or follow-up-window macro outcomes in the propensity score model.

## B. Recommended Features For Hazard Modeling

Purpose: model departure risk using baseline context plus post-Aliyah service exposure/timing variables.

{chr(10).join(f"- `{r.feature_name}`: {r.conceptual_cluster}; {r.justification}" for r in hazard.itertuples(index=False))}

## Features Excluded From Core Models

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in remove.itertuples(index=False))}

## Supplementary / Sensitivity Features

{chr(10).join(f"- `{r.feature_name}`: {r.justification}" for r in supp.itertuples(index=False))}
"""
    OUT_FINAL_SET.write_text(final_md)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = read_data()
    inventory = build_inventory(df)
    missing = missingness_summary(df, inventory)

    numeric = numeric_columns(df)
    numeric_df = df[numeric].apply(pd.to_numeric, errors="coerce")
    pearson = numeric_df.corr(method="pearson")
    spearman = numeric_df.corr(method="spearman")
    pearson.to_csv(OUT_PEARSON)
    spearman.to_csv(OUT_SPEARMAN)

    high_rows = high_corr_pairs(pearson, "pearson") + high_corr_pairs(spearman, "spearman")
    high_corr = pd.DataFrame(high_rows).sort_values(["abs_correlation_threshold", "correlation"], ascending=[False, False])
    high_corr.to_csv(OUT_HIGH_CORR, index=False)

    candidates = candidate_vif_features(inventory, numeric)
    vif = vif_analysis(df, candidates, high_corr)

    decisions = redundancy_decisions(inventory, missing, high_corr, vif)
    clusters = build_clusters(inventory, decisions)
    decisions.to_csv(ROOT / "feature_redundancy_decisions.csv", index=False)

    plot_heatmap(pearson, FIG_DIR / "pearson_correlation_heatmap.png", "Pearson Correlation Heatmap")
    plot_heatmap(spearman, FIG_DIR / "spearman_correlation_heatmap.png", "Spearman Correlation Heatmap")
    plot_vif(vif, FIG_DIR / "vif_ranking_chart.png")
    plot_clusters(clusters, FIG_DIR / "feature_cluster_visualization.png")

    write_reports(inventory, missing, high_corr, vif, decisions, clusters)

    print(f"Wrote {OUT_INVENTORY.name}")
    print(f"Wrote {OUT_MISSINGNESS.name}")
    print(f"Wrote {OUT_PEARSON.name}")
    print(f"Wrote {OUT_SPEARMAN.name}")
    print(f"Wrote {OUT_HIGH_CORR.name}")
    print(f"Wrote {OUT_VIF.name}")
    print(f"Wrote {OUT_CLUSTERS.name}")
    print("Wrote feature_redundancy_decisions.csv")
    print(f"Wrote {OUT_REDUNDANCY.name}")
    print(f"Wrote {OUT_FINAL_SET.name}")
    print(f"Wrote figures in {FIG_DIR.relative_to(ROOT)}")
    print(f"Numeric features: {len(numeric)}; VIF candidates: {len(candidates)}; high-corr rows: {len(high_corr)}")


if __name__ == "__main__":
    main()
