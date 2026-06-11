# Historical GDP Reconstruction Methodology

Scope: design a historically valid GDP reconstruction strategy for unresolved historical-country rows before any historical GDP values are merged into production features. This memo does not overwrite `data/features/gdp_pre_aliyah_features.csv` and does not silently map USSR to Russia or any other successor country.

## 1. Problem Statement

The production GDP feature table uses World Bank `NY.GDP.PCAP.PP.KD`, GDP per capita PPP in constant 2021 international dollars, joined through `origin_country_iso3`. This is appropriate for resolved modern ISO-3 countries.

However, GDP missingness is structurally non-random. Current GDP feature validation shows:

| Metric | Value |
|---|---:|
| Total cleaned rows | 1,628,784 |
| GDP missing rows | 585,425 |
| GDP missing percentage | 35.94% |
| USSR-origin missing rows | 562,002 |
| USSR share of all rows | 34.50% |

This is not ordinary missing data. It is caused mainly by historically valid origin labels that do not have a modern ISO-3 country code. Treating this as a standard imputation problem would damage measurement validity.

## 2. Historical GDP Source Research

The source comparison table is stored at:

`data/processed/historical_gdp_source_comparison.csv`

Summary:

| Source | Provider | Coverage | Historical entity support | PPP compatibility | Recommendation |
|---|---|---|---|---|---|
| Maddison Project Database 2023 | Bolt and van Zanden / Maddison Project | 1-2022, varies by entity | Explicitly includes extended series for former Soviet Union, former Yugoslavia, and former Czechoslovakia in OWID documentation | GDP per capita in 2011 international dollars | Recommended primary candidate |
| Penn World Table 10.01 | GGDC / UC Davis | 1950-2019, 183 countries | Strong modern panel, weaker for dissolved historical labels | PPP-adjusted national accounts | Secondary robustness source |
| OECD PPP / National Accounts | OECD | Mainly OECD/member and partner series | Weak for Soviet/Yugoslav historical entities | Strong official PPP methods | Not primary |
| World Bank WDI | World Bank | 1960-2025 columns, coverage varies | Modern ISO-3 country panel; does not solve historical labels | Current production source, 2021 international dollars | Keep as modern baseline |
| IMF WEO / IMF series | IMF | Modern macro series, release-dependent | Not ideal for dissolved-state reconstruction | PPP GDP available for modern economies | Not primary |

Key source evidence:

- Maddison Project Database 2023 covers 169 countries and aggregate regions from 1 AD to 2022, with GDP per capita and population estimates.
- Our World in Data's Maddison page states that the 2023 update extends series for former Czechoslovakia, former Soviet Union, and former Yugoslavia using GDP and population data for successor states.
- Maddison GDP per capita is reported in 2011 international dollars, while World Bank `NY.GDP.PCAP.PP.KD` is constant 2021 international dollars. These are related PPP concepts but not directly identical.

References:

- Maddison Project Database 2023, DataverseNL: https://www.dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/INZBF2
- OWID Maddison GDP per capita documentation: https://ourworldindata.org/grapher/gdp-per-capita-maddison-project-database
- Penn World Table: https://cid.ucdavis.edu/pwt
- OECD PPP methodology/data: https://www.oecd.org/en/data/datasets/purchasing-power-parities.html
- World Bank WDI indicator: https://api.worldbank.org/v2/en/indicator/NY.GDP.PCAP.PP.KD?downloadformat=csv

## 3. Compatibility With World Bank GDP

Historical GDP estimates can coexist with World Bank GDP only if they are kept source-flagged. They should not be treated as if they were the same measurement scale.

Main compatibility issues:

| Issue | Implication |
|---|---|
| PPP base year | Maddison uses 2011 international dollars; World Bank source uses constant 2021 international dollars. |
| Construction method | Maddison is an economic-history reconstruction; World Bank is a modern WDI country-year indicator. |
| Chain-linking | Maddison links long-run historical series and PPP benchmarks differently from WDI. |
| Historical aggregates | Former USSR/Yugoslavia/Czechoslovakia series may be reconstructed from successor states, not directly observed historical national accounts for all years. |
| Interpretation | A Maddison historical value measures historical aggregate living standards, not the exact same construct as WDI 2021-dollar GDP. |

Normalization can reduce scale differences in later modeling, especially if GDP is log-transformed and source indicators are included. Normalization does not eliminate measurement-design differences. Therefore, any integrated GDP table must include `gdp_source_type`, `gdp_source_name`, `gdp_price_basis`, and `historical_gdp_compatibility_flag`.

## 4. USSR Reconstruction Strategy Options

### A. Historical USSR-Level GDP

Use USSR or former Soviet Union as a standalone macroeconomic entity using Maddison-style historical GDP per capita.

Advantages:

- Historically valid at the level of the recorded origin label.
- Avoids artificial mapping to Russia.
- Recovers the largest block of structured missingness.
- Reproducible if source series and transformation are documented.

Disadvantages:

- USSR-level GDP masks republic-level heterogeneity.
- If using post-1991 former-USSR aggregate series, it becomes an FSU aggregate rather than a sovereign-state GDP.
- Not fully comparable to World Bank 2021-dollar GDP.

Assessment: best primary strategy for GDP if kept in a separate historical-source layer and clearly flagged.

### B. Successor-Country Inference

Infer likely Soviet republic using other fields such as city, language, ethnicity, source-system subcodes, or last residence.

Advantages:

- Could produce republic-level specificity if valid variables exist.
- Would allow World Bank successor-country GDP joins.

Disadvantages:

- Current extract does not contain reliable republic/city/language variables.
- Profession, family type, and year are not valid proxies for republic.
- High risk of irreproducible or biased classification.

Assessment: not feasible with current data.

### C. Cohort-Level Proxy GDP

Estimate GDP for USSR immigrants using cohort-level statistics, such as known distribution of FSU immigrants by republic from external demographic studies.

Advantages:

- Could approximate the origin mix of the Aliyah wave.
- May reduce measurement error relative to Russia-only mapping.

Disadvantages:

- Requires external cohort composition data and assumptions.
- Would assign the same proxy to heterogeneous individuals.
- Methodological complexity may exceed the benefit unless data are strong.

Assessment: possible sensitivity analysis, not primary.

### D. Leave GDP Missing

Keep USSR GDP missing in production features.

Advantages:

- Avoids false precision.
- Fully transparent.

Disadvantages:

- Leaves 562,002 rows missing for GDP.
- Complete-case analysis would severely bias the sample.
- Missingness would almost equal membership in the early-1990s FSU Aliyah wave.

Assessment: acceptable baseline, not sufficient as the only policy.

## 5. Recommended GDP Policy

Primary recommendation:

Use Maddison Project Database 2023 as the candidate source for a separate historical GDP layer for:

- `בריה"מ` / former Soviet Union
- `יוגוסלביה` / former Yugoslavia
- `צ'כוסלובקיה` / former Czechoslovakia

Do not use Maddison values to overwrite World Bank GDP. Instead, create a separate `historical_gdp_features.csv` table and later integrate with the production GDP table through a source-aware derived table.

Do not reconstruct East Germany, West Germany, or South Vietnam in the primary pipeline unless a specialized, well-documented source is acquired. Their combined row count is tiny, and a weak reconstruction would add more methodological risk than value.

Why not USSR -> Russia:

- Russia is only one Soviet successor republic.
- Soviet Jewish populations were distributed across multiple republics.
- GDP, antisemitism, community size, and mobility conditions varied substantially within the USSR.
- Russia-only mapping would be a geopolitical assumption disguised as cleaning.

Why not drop USSR:

- USSR rows are 34.50% of the cleaned dataset.
- Dropping them would remove the central early-1990s immigration wave.
- The analytic sample would become historically and demographically distorted.

## 6. Proposed Implementation Schema

Proposed table:

`data/features/historical_gdp_features.csv`

Schema:

| Column | Meaning |
|---|---|
| `immigrant_id` | row-level ID |
| `origin_country` | original Hebrew origin-country label |
| `historical_entity_key` | standardized historical entity key, e.g. `FORMER_USSR` |
| `aliyah_year` | immigrant Aliyah year |
| `historical_gdp_source_year_used` | source years used under the selected pre-Aliyah strategy |
| `historical_origin_gdp_per_capita_ppp` | historical GDP per capita value |
| `historical_israel_gdp_per_capita_ppp` | Israel comparison value on same historical source scale if available |
| `historical_gdp_gap_absolute` | Israel minus historical-origin GDP |
| `historical_gdp_gap_ratio` | historical origin divided by Israel |
| `gdp_source_type` | `maddison_historical`, `world_bank_modern`, or `unresolved` |
| `gdp_source_name` | source dataset name |
| `gdp_price_basis` | e.g. `2011 international dollars` |
| `historical_gdp_compatibility_flag` | e.g. `not_directly_comparable_to_world_bank_2021_intl_dollars` |
| `historical_gdp_missing_flag` | boolean |
| `historical_gdp_quality_flag` | source/coverage quality note |

The table should remain separate from `gdp_pre_aliyah_features.csv`.

## 7. Proposed Integration Strategy

Do not overwrite production World Bank GDP. Instead:

1. Keep `gdp_pre_aliyah_features.csv` unchanged as the modern World Bank GDP table.
2. Build `historical_gdp_features.csv` only for historical entities.
3. Create a later optional combined view/table, for example `gdp_pre_aliyah_features_source_aware.csv`.
4. In that combined table:
   - use World Bank GDP where `origin_country_iso3` is resolved;
   - use Maddison historical GDP only for approved historical entities;
   - keep unresolved groups missing;
   - include `gdp_source_type`, `gdp_source_name`, `gdp_price_basis`, and compatibility flags.

This avoids silently mixing sources and supports robustness checks.

## 8. Feasibility Analysis

Feasibility output:

`data/processed/historical_gdp_feasibility_analysis.csv`

Potential recovery if Maddison historical aggregate series are validated:

| Entity | Missing rows | Potentially recoverable | Recommended status |
|---|---:|---:|---|
| USSR / former Soviet Union | 562,002 | 562,002 | high feasibility |
| Former Yugoslavia | 1,954 | 1,954 | high feasibility |
| Former Czechoslovakia | 272 | 272 | high feasibility |
| East Germany | 4 | 0 | low feasibility for primary pipeline |
| West Germany | 28 | 0 | low feasibility for primary pipeline |
| South Vietnam | 6 | 0 | low feasibility for primary pipeline |

Aggregate effect:

| Metric | Rows |
|---|---:|
| Current GDP missing rows | 585,425 |
| Potentially recoverable rows | 564,228 |
| Remaining missing after feasible historical reconstruction | 21,197 |

This would reduce GDP missingness from 35.94% to approximately 1.30%, if and only if the Maddison historical series are acquired, validated, and kept source-flagged.

## 9. Presentation-Ready Explanation

Historical countries create a macro-feature challenge because standard World Bank GDP data are organized by modern ISO-3 country codes. Some immigrant records, especially `בריה"מ`, refer to historical geopolitical entities rather than current countries. Mapping USSR to Russia would be misleading because the Soviet Union included many republics with different economic and Jewish-community conditions.

Historical GDP reconstruction is preferable when a credible economic-history source represents the historical entity directly. The Maddison Project Database is the strongest candidate because it provides long-run PPP-adjusted GDP per capita estimates and explicitly includes extended series for former USSR, former Yugoslavia, and former Czechoslovakia.

The reconstructed GDP values should not silently replace World Bank GDP. They should be stored in a separate historical GDP layer with source flags, price-basis flags, and compatibility warnings. This preserves transparency and allows later robustness checks.

The main limitation is comparability: Maddison uses 2011 international dollars and historical reconstruction methods, while the World Bank feature uses constant 2021 international dollars. These measures are related but not identical. Later models must include source indicators and sensitivity checks.

## 10. Bottom Line

Historical GDP reconstruction is academically defensible for USSR, Yugoslavia, and Czechoslovakia if based on Maddison Project Database 2023 and kept separate from World Bank GDP. It is not defensible to map USSR to Russia or to drop USSR rows as a default.

Recommended next implementation step, only after approval:

Download and validate the Maddison Project Database 2023 or the OWID Maddison-derived CSV, inspect entity names and coverage for former USSR/Yugoslavia/Czechoslovakia, and build `data/features/historical_gdp_features.csv` as a separate source-aware feature table.
