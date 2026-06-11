from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FEATURES = DATA / "features"
PROCESSED = DATA / "processed"
DOCS = ROOT / "docs"

IMMIGRANTS = PROCESSED / "immigrants_clean_pre_2023.csv"
GDP = FEATURES / "gdp_pre_aliyah_features_harmonized.csv"
GDP_GAP = FEATURES / "gdp_gap_features_harmonized.csv"
JEWISH = FEATURES / "jewish_community_pre_aliyah.csv"
PASSPORT_CURRENT = PROCESSED / "passport_strength_redundancy_analysis_sample.csv"
PASSPORT_RECOVERED = PROCESSED / "passport_strength_demig_recovered_rows.csv"
ANTISEMITISM = FEATURES / "antisemitism_pre_aliyah.csv"
JEWISH_SHARE = FEATURES / "non_jewish_probability_pre_aliyah.csv"
MASTER_OUT = PROCESSED / "master_pre_aliyah_feature_dataset.csv"


def pct(n: int | float, total: int | float) -> float:
    return float(n) / float(total) * 100 if total else np.nan


def load_master_ids() -> pd.DataFrame:
    return pd.read_csv(
        IMMIGRANTS,
        usecols=["immigrant_id", "שנת עליה", "ארץ מוצא", "האם עזב?"],
    ).rename(
        columns={
            "שנת עליה": "aliyah_year",
            "ארץ מוצא": "origin_country",
            "האם עזב?": "left_israel",
        }
    )


def passport_combined() -> pd.DataFrame:
    frames = []
    if PASSPORT_CURRENT.exists():
        cur = pd.read_csv(
            PASSPORT_CURRENT,
            usecols=[
                "immigrant_id",
                "origin_country_iso3",
                "aliyah_year",
                "passport_strength_score",
                "passport_strength_source",
            ],
        )
        cur["passport_source_detail"] = cur["passport_strength_source"]
        cur["passport_source_flag"] = "current_source_table"
        frames.append(cur)
    if PASSPORT_RECOVERED.exists():
        rec = pd.read_csv(
            PASSPORT_RECOVERED,
            usecols=[
                "immigrant_id",
                "origin_country_iso3",
                "aliyah_year",
                "passport_strength_score",
                "source_type_after_reconstruction",
                "coverage_stage",
            ],
        ).rename(columns={"source_type_after_reconstruction": "passport_strength_source"})
        rec["passport_source_detail"] = rec["coverage_stage"]
        rec["passport_source_flag"] = "demig_recovered_source_backed"
        frames.append(rec)
    if not frames:
        return pd.DataFrame(
            columns=[
                "immigrant_id",
                "origin_country_iso3",
                "aliyah_year",
                "passport_strength_score",
                "passport_strength_source",
                "passport_source_detail",
                "passport_source_flag",
            ]
        )
    df = pd.concat(frames, ignore_index=True)
    df["source_priority"] = np.where(df["passport_source_flag"].eq("current_source_table"), 0, 1)
    df = df.sort_values(["immigrant_id", "source_priority"]).drop_duplicates("immigrant_id")
    return df.drop(columns=["source_priority"])


def row_validation(master: pd.DataFrame) -> pd.DataFrame:
    specs = [
        ("GDP per capita PPP", GDP, ["final_origin_gdp_per_capita_ppp"]),
        ("GDP Gap relative to Israel", GDP_GAP, ["gdp_gap_ratio", "gdp_gap_absolute"]),
        ("Jewish Community Size", JEWISH, ["jewish_population_size", "jewish_population_log"]),
        ("Passport Strength", None, ["passport_strength_score"]),
        ("Antisemitism Environment Index", ANTISEMITISM, ["antisemitism_score"]),
        ("Jewish Share / Jewish Rarity", JEWISH_SHARE, ["jewish_share", "non_jewish_probability"]),
    ]
    passport = passport_combined()
    rows = []
    master_ids = set(master["immigrant_id"])
    for name, path, value_cols in specs:
        if name == "Passport Strength":
            df = passport
            feature_table = "combined passport artifacts"
        else:
            df = pd.read_csv(path)
            feature_table = str(path.relative_to(ROOT))
        total_rows = len(df)
        unique_ids = df["immigrant_id"].nunique()
        duplicates = total_rows - unique_ids
        ids = set(df["immigrant_id"])
        missing_ids = len(master_ids - ids)
        extra_ids = len(ids - master_ids)
        missing_row_mask = pd.Series(False, index=df.index)
        invalid_row_mask = pd.Series(False, index=df.index)
        for col in value_cols:
            if col in df.columns:
                missing_row_mask = missing_row_mask | df[col].isna()
                if col in {
                    "final_origin_gdp_per_capita_ppp",
                    "gdp_gap_ratio",
                    "jewish_population_size",
                    "jewish_population_log",
                    "passport_strength_score",
                }:
                    invalid_row_mask = invalid_row_mask | df[col].lt(0).fillna(False)
                if col == "antisemitism_score":
                    valid = df[col].dropna()
                    invalid_row_mask = invalid_row_mask | df[col].lt(0).fillna(False) | df[col].gt(100).fillna(False)
                if col in {"jewish_share", "non_jewish_probability"}:
                    valid = df[col].dropna()
                    invalid_row_mask = invalid_row_mask | df[col].lt(0).fillna(False) | df[col].gt(1).fillna(False)
        rows.append(
            {
                "feature_name": name,
                "feature_table": feature_table,
                "total_rows": total_rows,
                "master_total_rows": len(master),
                "unique_immigrant_ids": unique_ids,
                "duplicate_immigrant_ids": duplicates,
                "master_ids_missing_from_feature_table": missing_ids,
                "feature_ids_not_in_master": extra_ids,
                "missing_feature_rows": int(missing_row_mask.sum()),
                "invalid_feature_rows": int(invalid_row_mask.sum()),
                "join_integrity": "pass" if extra_ids == 0 and duplicates == 0 else "fail",
                "every_immigrant_exactly_one_feature_row": "YES"
                if total_rows == len(master) and unique_ids == len(master) and duplicates == 0 and missing_ids == 0 and extra_ids == 0
                else "NO",
                "affected_rows_if_no": 0
                if total_rows == len(master) and unique_ids == len(master) and duplicates == 0 and missing_ids == 0 and extra_ids == 0
                else max(missing_ids, duplicates, extra_ids),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "feature_row_level_validation.csv", index=False)
    return out


def inventory(master: pd.DataFrame) -> pd.DataFrame:
    total = len(master)
    gdp = pd.read_csv(GDP, usecols=["final_origin_gdp_per_capita_ppp", "gdp_source"])
    gap = pd.read_csv(GDP_GAP, usecols=["gdp_gap_ratio", "origin_gdp_gap_source_type", "gdp_gap_missing_flag"])
    jew = pd.read_csv(JEWISH, usecols=["jewish_population_size", "missing_flag", "source_year_used", "reconstruction_method"])
    anti = pd.read_csv(ANTISEMITISM, usecols=["antisemitism_score", "missing_flag", "source_year_used", "reconstruction_method"])
    passport = passport_combined()
    js = pd.read_csv(JEWISH_SHARE, usecols=["jewish_share", "missing_flag", "source_year_used"])

    rows = [
        {
            "feature_name": "GDP per capita PPP",
            "feature_definition": "Origin-country GDP per capita PPP before Aliyah.",
            "sources": "World Bank WDI PPP; Maddison historical reconstruction",
            "source_years": "1990-2021 World Bank windows; historical Maddison for historical entities",
            "coverage_pct": pct(gdp["final_origin_gdp_per_capita_ppp"].notna().sum(), total),
            "missing_pct": pct(gdp["final_origin_gdp_per_capita_ppp"].isna().sum(), total),
            "historical_country_handling": "Maddison historical reconstruction for USSR/historical entities where World Bank coverage fails.",
            "current_recommendation": "CORE FEATURE",
        },
        {
            "feature_name": "GDP Gap relative to Israel",
            "feature_definition": "Origin GDP PPP divided by Israel GDP PPP and absolute GDP distance, source-matched by period.",
            "sources": "World Bank WDI PPP; Maddison historical GDP including Israel reconstruction",
            "source_years": "World Bank / Maddison pre-Aliyah aligned windows",
            "coverage_pct": pct((~gap["gdp_gap_missing_flag"]).sum(), total),
            "missing_pct": pct(gap["gdp_gap_missing_flag"].sum(), total),
            "historical_country_handling": "Source-consistent Maddison origin and Israel historical reconstruction.",
            "current_recommendation": "CORE FEATURE",
        },
        {
            "feature_name": "Jewish Community Size",
            "feature_definition": "Core Jewish population size in the origin country/entity.",
            "sources": "AJYB/DellaPergola World Jewish Population; Berman Jewish DataBank historical report; local 2020 extracted table",
            "source_years": "1990 historical entities/republics; 2020 country panel for many modern origins",
            "coverage_pct": pct((~jew["missing_flag"]).sum(), total),
            "missing_pct": pct(jew["missing_flag"].sum(), total),
            "historical_country_handling": "Strong for FSU and selected historical entities; non-FSU often 2020 proxy.",
            "current_recommendation": "SUPPLEMENTARY FEATURE",
        },
        {
            "feature_name": "Passport Strength",
            "feature_definition": "Origin-country passport mobility / visa-free access around Aliyah year.",
            "sources": "DEMIG VISA / IATA TIM; Henley Passport Index",
            "source_years": "DEMIG/IATA 1990-2005; Henley 2006-2025; reconstructed source-backed DEMIG rows",
            "coverage_pct": pct(passport["passport_strength_score"].notna().sum(), total),
            "missing_pct": pct(total - passport["passport_strength_score"].notna().sum(), total),
            "historical_country_handling": "No GDP-based imputation; remaining historical country gaps systematic.",
            "current_recommendation": "SUPPLEMENTARY FEATURE",
        },
        {
            "feature_name": "Antisemitism Environment Index",
            "feature_definition": "Origin-country antisemitic attitude/environment score, mostly ADL Global 100 2014 with approximations.",
            "sources": "ADL Global 100 2014; regional/successor approximations",
            "source_years": "Mostly 2014 snapshot",
            "coverage_pct": pct((~anti["missing_flag"]).sum(), total),
            "missing_pct": pct(anti["missing_flag"].sum(), total),
            "historical_country_handling": "Weighted successor/regional approximations for historical entities; not true historical exposure.",
            "current_recommendation": "SUPPLEMENTARY FEATURE",
        },
        {
            "feature_name": "Jewish Share / Jewish Rarity",
            "feature_definition": "Jewish population share / non-Jewish probability / residents-per-Jew rarity transformations.",
            "sources": "Derived from Jewish Community Size source/share values",
            "source_years": "1990 for FSU historical estimates; 2020 snapshot for many non-FSU countries",
            "coverage_pct": pct((~js["missing_flag"]).sum(), total),
            "missing_pct": pct(js["missing_flag"].sum(), total),
            "historical_country_handling": "Hybrid; not true Aliyah-year panel. Failed temporal/robustness audit.",
            "current_recommendation": "REMOVE",
        },
    ]
    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "feature_inventory_audit.csv", index=False)
    return out


def temporal_validity(master: pd.DataFrame) -> pd.DataFrame:
    total = len(master)
    rows = []

    gdp = pd.read_csv(GDP, usecols=["gdp_source"])
    for source, count in gdp["gdp_source"].value_counts(dropna=False).items():
        cat = {
            "world_bank": "A. Same/pre-Aliyah source-period data",
            "maddison_historical": "B. Historical period reconstruction",
            "missing": "missing",
        }.get(str(source), "unknown")
        rows.append({"feature_name": "GDP per capita PPP", "temporal_category": cat, "source_method": source, "rows": count, "percentage": pct(count, total)})

    gap = pd.read_csv(GDP_GAP, usecols=["origin_gdp_gap_source_type"])
    for source, count in gap["origin_gdp_gap_source_type"].value_counts(dropna=False).items():
        cat = {
            "world_bank": "A. Same/pre-Aliyah source-period data",
            "maddison_historical": "B. Historical period reconstruction",
            "missing": "missing",
        }.get(str(source), "unknown")
        rows.append({"feature_name": "GDP Gap relative to Israel", "temporal_category": cat, "source_method": source, "rows": count, "percentage": pct(count, total)})

    jew = pd.read_csv(JEWISH, usecols=["reconstruction_method"])
    for method, count in jew["reconstruction_method"].value_counts(dropna=False).items():
        m = str(method)
        if "missing" in m:
            cat = "missing"
        elif "historical" in m:
            cat = "B. Historical period reconstruction"
        elif m == "direct_country_2020_estimate":
            cat = "A. Same/pre-Aliyah source-period data"
        elif "2020" in m:
            cat = "D. Modern snapshot approximation"
        else:
            cat = "C. Cross-sectional proxy"
        rows.append({"feature_name": "Jewish Community Size", "temporal_category": cat, "source_method": method, "rows": count, "percentage": pct(count, total)})

    passport = passport_combined()
    passport_covered = passport["passport_strength_score"].notna().sum()
    rows.append({"feature_name": "Passport Strength", "temporal_category": "A. Same/pre-Aliyah source-period data", "source_method": "DEMIG/IATA/Henley source-backed covered rows", "rows": passport_covered, "percentage": pct(passport_covered, total)})
    rows.append({"feature_name": "Passport Strength", "temporal_category": "missing", "source_method": "uncovered historical/current rows", "rows": total - passport_covered, "percentage": pct(total - passport_covered, total)})

    anti = pd.read_csv(ANTISEMITISM, usecols=["reconstruction_method", "missing_flag"])
    for method, count in anti["reconstruction_method"].fillna("missing").value_counts(dropna=False).items():
        m = str(method)
        if m == "direct_country_score":
            cat = "C. Cross-sectional proxy"
        elif m == "missing":
            cat = "missing"
        else:
            cat = "D. Modern snapshot approximation"
        rows.append({"feature_name": "Antisemitism Environment Index", "temporal_category": cat, "source_method": method, "rows": count, "percentage": pct(count, total)})

    js_summary = pd.read_csv(PROCESSED / "jewish_share_temporal_validity_summary.csv")
    for _, row in js_summary[js_summary["dimension"].eq("assignment_method")].iterrows():
        method = row["category"]
        if method == "historical country-year match":
            cat = "B. Historical period reconstruction"
        elif method == "country + aliyah year":
            cat = "A. Same/pre-Aliyah source-period data"
        elif method == "2020 snapshot approximation":
            cat = "D. Modern snapshot approximation"
        elif method == "modern-country approximation":
            cat = "D. Modern snapshot approximation"
        else:
            cat = "missing"
        rows.append({"feature_name": "Jewish Share / Jewish Rarity", "temporal_category": cat, "source_method": method, "rows": int(row["rows"]), "percentage": float(row["percentage"])})

    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "feature_temporal_validity_audit.csv", index=False)
    return out


def construct_validity() -> pd.DataFrame:
    rows = [
        ("GDP per capita PPP", "Economic development/material origin-country economic context", "Strong", "Well-established GDP PPP measure; strong coverage and historical reconstruction."),
        ("GDP Gap relative to Israel", "Relative economic similarity/opportunity distance between origin and Israel", "Strong", "Source-consistent origin/Israel matching; repaired historical Israel denominator."),
        ("Jewish Community Size", "Scale of origin-country Jewish community/network context", "Moderate", "Conceptually meaningful but not fully annual; 2020 snapshots for many non-FSU origins."),
        ("Passport Strength", "Global mobility opportunity and visa-free access", "Moderate", "Measures mobility, but overlaps with GDP and has systematic missing historical entities."),
        ("Antisemitism Environment Index", "Antisemitic social environment/context", "Moderate", "ADL attitudes measure is credible but mostly 2014 snapshot and heavily confounded."),
        ("Jewish Share / Jewish Rarity", "Rarity of being Jewish at Aliyah-year origin environment", "Weak", "Temporal validation and robustness fail; mostly hybrid/modern proxy."),
    ]
    out = pd.DataFrame(rows, columns=["feature_name", "intended_construct", "construct_validity_rating", "justification"])
    out.to_csv(PROCESSED / "feature_construct_validity_assessment.csv", index=False)
    return out


def build_master(master: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    gdp = pd.read_csv(GDP).rename(
        columns={
            "final_origin_gdp_per_capita_ppp": "gdp_origin_ppp",
            "gdp_source": "gdp_source_flag",
        }
    )[["immigrant_id", "gdp_origin_ppp", "gdp_source_flag"]]
    gdp["gdp_missing_flag"] = gdp["gdp_origin_ppp"].isna()

    gap = pd.read_csv(GDP_GAP)[
        [
            "immigrant_id",
            "gdp_gap_ratio",
            "gdp_gap_absolute",
            "origin_gdp_gap_source_type",
            "source_consistency_status",
            "gdp_gap_missing_flag",
        ]
    ].rename(columns={"origin_gdp_gap_source_type": "gdp_gap_source_flag"})

    jew = pd.read_csv(JEWISH)[
        [
            "immigrant_id",
            "jewish_population_size",
            "jewish_population_log",
            "source_name",
            "reconstruction_method",
            "missing_flag",
            "approximation_flag",
        ]
    ].rename(
        columns={
            "source_name": "jewish_community_source",
            "reconstruction_method": "jewish_community_source_flag",
            "missing_flag": "jewish_community_missing_flag",
            "approximation_flag": "jewish_community_approximation_flag",
        }
    )

    passport = passport_combined()[["immigrant_id", "passport_strength_score", "passport_strength_source", "passport_source_flag"]]

    anti = pd.read_csv(ANTISEMITISM)[
        ["immigrant_id", "antisemitism_score", "antisemitism_source", "reconstruction_method", "missing_flag", "approximation_flag"]
    ].rename(
        columns={
            "reconstruction_method": "antisemitism_source_flag",
            "missing_flag": "antisemitism_missing_flag",
            "approximation_flag": "antisemitism_approximation_flag",
        }
    )

    out = master.merge(gdp, on="immigrant_id", how="left")
    out = out.merge(gap, on="immigrant_id", how="left")
    out = out.merge(jew, on="immigrant_id", how="left")
    out = out.merge(passport, on="immigrant_id", how="left")
    out = out.merge(anti, on="immigrant_id", how="left")
    out["passport_strength_missing_flag"] = out["passport_strength_score"].isna()
    out.to_csv(MASTER_OUT, index=False)

    rows = []
    for col, flag in [
        ("gdp_origin_ppp", "gdp_missing_flag"),
        ("gdp_gap_ratio", "gdp_gap_missing_flag"),
        ("jewish_population_log", "jewish_community_missing_flag"),
        ("passport_strength_score", "passport_strength_missing_flag"),
        ("antisemitism_score", "antisemitism_missing_flag"),
    ]:
        rows.append(
            {
                "master_dataset_path": str(MASTER_OUT.relative_to(ROOT)),
                "total_rows": len(out),
                "unique_immigrant_ids": out["immigrant_id"].nunique(),
                "duplicate_immigrant_ids": len(out) - out["immigrant_id"].nunique(),
                "feature_column": col,
                "missing_rows": int(out[col].isna().sum()),
                "missing_flag_column": flag,
                "missing_flag_true_rows": int(out[flag].fillna(True).sum()) if flag in out.columns else np.nan,
            }
        )
    audit = pd.DataFrame(rows)
    audit.to_csv(PROCESSED / "master_feature_dataset_audit.csv", index=False)
    return out, audit


def redundancy(master_features: pd.DataFrame) -> pd.DataFrame:
    cols = {
        "GDP per capita PPP": "gdp_origin_ppp",
        "GDP Gap ratio": "gdp_gap_ratio",
        "Jewish Community Size log": "jewish_population_log",
        "Passport Strength": "passport_strength_score",
        "Antisemitism Environment Index": "antisemitism_score",
    }
    rows = []
    for i, (a_name, a_col) in enumerate(cols.items()):
        for b_name, b_col in list(cols.items())[i + 1 :]:
            sub = master_features[[a_col, b_col]].dropna()
            rows.append(
                {
                    "feature_a": a_name,
                    "feature_b": b_name,
                    "n": len(sub),
                    "pearson": sub[a_col].corr(sub[b_col], method="pearson") if len(sub) >= 3 else np.nan,
                    "spearman": sub[a_col].corr(sub[b_col], method="spearman") if len(sub) >= 3 else np.nan,
                }
            )
    out = pd.DataFrame(rows)
    out.to_csv(PROCESSED / "feature_redundancy_matrix.csv", index=False)
    return out


def source_review_md() -> None:
    md = """# Feature Source Review

## GDP Per Capita PPP

Source defensibility: **Strong.** World Bank WDI PPP is a standard macroeconomic source. Maddison historical reconstruction is academically defensible for historical entities and long-run GDP.

Temporal alignment: **Strong/Moderate.** The feature uses pre-Aliyah source windows rather than arbitrary modern snapshots. Historical entities are reconstructed rather than silently mapped to successor states.

Remaining weakness: GDP is a national aggregate and does not capture individual socioeconomic status.

## GDP Gap Relative to Israel

Source defensibility: **Strong.** Uses World Bank with World Bank and Maddison with Maddison. The repaired layer reconstructs Israel Maddison GDP for historical cohorts, avoiding mixed-source origin/Israel ratios.

Temporal alignment: **Strong.** This is one of the cleanest features after repair.

Historical entities: USSR-style cohorts are source-consistent. This feature is thesis-ready.

## Jewish Community Size

Source defensibility: **Moderate.** AJYB/DellaPergola/Berman DataBank are academically credible. However, the available implementation combines 1990 historical estimates for FSU/historical entities with a 2020 country panel for many non-FSU origins.

Temporal alignment: **Moderate/Weak.** Strong for FSU-style historical handling, weaker for USA, France, Argentina, Canada, and other non-FSU countries where 2020 estimates are used for earlier Aliyah years.

Recommendation: keep only as supplementary context unless a country-year Jewish-population panel is built.

## Passport Strength

Source defensibility: **Moderate/Strong.** DEMIG VISA/IATA TIM and Henley are credible for mobility access. The reconstruction avoided GDP-based imputation.

Temporal alignment: **Moderate.** Covered rows are source-backed by year/source period, but remaining missingness is systematic, especially historical entities.

Recommendation: supplementary mobility-opportunity feature, not core, because of high GDP correlation and incomplete coverage.

## Antisemitism Environment Index

Source defensibility: **Moderate.** ADL Global 100 is a credible attitude survey, but it is mainly a 2014 cross-sectional attitude measure.

Temporal alignment: **Weak.** The feature is not a true historical exposure measure for 1990-2022. Historical-country handling relies on successor/regional approximations.

Recommendation: supplementary contextual feature only, with explicit caveats.

## Jewish Share / Jewish Rarity

Source defensibility: **Weak for intended construct.** It is derived from the Jewish Community Size source, but temporal validation shows the feature does not reliably measure Jewish rarity at Aliyah year.

Temporal alignment: **Weak.** Only 12.54% exact same-year alignment; many non-FSU origins use 2020 snapshots.

Recommendation: remove from thesis.

## Historical Entity Review

- **USSR:** Strongest handling in GDP/GDP-gap and Jewish Community Size; weak/missing in Passport; approximated in Antisemitism; Jewish Share still not robust.
- **Yugoslavia / Czechoslovakia:** GDP/GDP-gap and Jewish Community have explicit historical handling; Antisemitism uses successor weighting; Passport remains difficult.
- **East/West Germany:** Some explicit handling in Jewish Community, but source-backed share denominators were insufficient for Jewish Share; GDP and GDP-gap are stronger than social-context features.
"""
    (DOCS / "feature_source_review.md").write_text(md)


def final_review_md(inventory_df: pd.DataFrame, row_df: pd.DataFrame, temporal_df: pd.DataFrame, construct_df: pd.DataFrame, redundancy_df: pd.DataFrame, master_audit: pd.DataFrame) -> None:
    md = f"""# Final Pre-Aliyah Feature Governance Review

## Executive Decision

The retained feature set should be:

- **Core:** GDP per capita PPP; GDP Gap relative to Israel
- **Supplementary:** Jewish Community Size; Passport Strength; Antisemitism Environment Index
- **Remove:** Jewish Share / Jewish Rarity

## 1. Scientifically Strongest Features

The strongest features are **GDP per capita PPP** and **GDP Gap relative to Israel**. They have defensible sources, source-family consistency, historical reconstruction, and clear interpretation. GDP Gap is especially strong after the Maddison Israel reconstruction because it avoids the earlier denominator inconsistency.

## 2. Main Results Chapter

Recommended main results features:

1. GDP per capita PPP
2. GDP Gap relative to Israel

These are the most historically and methodologically defensible pre-Aliyah features.

## 3. Supporting Context Features

Recommended supporting/context features:

- **Passport Strength:** useful mobility-opportunity context, but correlated with GDP and not fully covered.
- **Antisemitism Environment:** conceptually distinct, but mostly a 2014 snapshot and heavily confounded with origin-country development/mobility.
- **Jewish Community Size:** meaningful diaspora/community context, but only supplementary because non-FSU rows often use 2020 country estimates.

## 4. Removed Feature

**Jewish Share / Jewish Rarity** should be removed. It fails temporal validity and robustness. It does not cleanly measure Jewish rarity at Aliyah year, and alternative transformations did not produce a stable relationship beyond existing features.

## 5. Row-Level Integrity

All formal full feature tables except Passport Strength are one row per immigrant. Passport Strength exists as combined source artifacts rather than a complete production table; the master dataset now resolves this by attaching available passport scores and explicit missing flags.

Master dataset created:

`data/processed/master_pre_aliyah_feature_dataset.csv`

Master audit:

{markdown_table(master_audit)}

## 6. Redundancy Findings

{markdown_table(redundancy_df)}

Key interpretation:

- Passport Strength overlaps substantially with GDP/GDP-gap, supporting its supplementary status.
- Jewish Community Size is not purely GDP, but temporal limitations keep it supplementary.
- Antisemitism is conceptually distinct but empirically confounded and temporally weak.

## 7. Remaining Methodological Weaknesses Before Modeling

1. Passport Strength should either be accepted as missing-not-at-random supplementary context or excluded from models that require full denominator consistency.
2. Antisemitism should not be interpreted causally or as historical exposure; it is a contextual attitude environment proxy.
3. Jewish Community Size should not be over-described as exact pre-Aliyah annual exposure.
4. Any regression/modeling stage should include missingness flags and sensitivity checks by cohort/origin region.
5. Jewish Share / Jewish Rarity should not be included in main models or thesis visuals.

## Final Recommendation

Proceed with GDP and GDP Gap as the main thesis-ready pre-Aliyah features. Use Passport Strength, Antisemitism, and Jewish Community Size as carefully caveated supporting context only. Remove Jewish Share / Jewish Rarity from the thesis.
"""
    (DOCS / "final_feature_governance_review.md").write_text(md)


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
    PROCESSED.mkdir(exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    master = load_master_ids()
    inventory_df = inventory(master)
    row_df = row_validation(master)
    temporal_df = temporal_validity(master)
    construct_df = construct_validity()
    master_features, master_audit = build_master(master)
    redundancy_df = redundancy(master_features)
    source_review_md()
    final_review_md(inventory_df, row_df, temporal_df, construct_df, redundancy_df, master_audit)

    print("Feature inventory")
    print(inventory_df.to_string(index=False))
    print("\nRow validation")
    print(row_df.to_string(index=False))
    print("\nMaster audit")
    print(master_audit.to_string(index=False))
    print("\nRedundancy")
    print(redundancy_df.to_string(index=False))


if __name__ == "__main__":
    main()
