# Pre-Aliyah Feature Engineering Methodology

Project: prediction of whether new immigrants to Israel eventually leave the country.

Scope of this document: initial cleaning, row-level ID creation, exclusion of Aliyah years 2023-2025, and pre-Aliyah feature engineering only. It explicitly excludes predictive modeling, PNP regression, hazard regression, and post-Aliyah behavioral features.

## 1. Feature Inventory

| Feature table | Feature class | Unit of observation | Source status | Year alignment | Main engineered value |
|---|---|---:|---|---|---|
| `family_cell_type.csv` | demographic, control variable | immigrant | Built from immigrant extract | not applicable | `family_cell_type` |
| `antisemitism_index.csv` | social, identity/community, push factor | immigrant-country-year | Pending source acquisition | nearest previous source year | `antisemitism_index` |
| `gdp_pre_aliyah_features.csv` | economic, push/pull context | immigrant-country-year | Built from World Bank PPP constant-dollar source | rolling 3-year pre-Aliyah average | `origin_gdp_per_capita_ppp`, `israel_gdp_per_capita_ppp`, `gdp_gap_absolute`, `gdp_gap_ratio` |
| `passport_strength.csv` | mobility/institutional, control/push factor | immigrant-country-year | Partially staged | nearest previous source year | `passport_strength` |
| `jewish_community_size.csv` | identity/community, demographic | immigrant-country-year | Pending source-backed country-year file | nearest previous source year | `jewish_population` |
| `happiness_index.csv` | social/economic quality of life, push factor | immigrant-country-year | Pending source acquisition | rolling 3-year pre-Aliyah average | `happiness_score` |
| `non_jewish_population_share.csv` | demographic/social context, control variable | immigrant-country-year | Pending Jewish population source | nearest previous source year | `non_jewish_population_share` |

Every feature table must include `immigrant_id`, `origin_country`, `origin_iso3` when available, `aliyah_year`, source variables used in construction, the engineered value, `source_year_used` where relevant, and missing or quality indicators where they change interpretation.

## 2. Initial Cleaning and ID Methodology

The raw extract is `data/unified_dataset.csv`. The current extract contains 1,714,999 rows. The existing `person_id` is unique in the current file, but the project should not rely on a business-system identifier alone unless the data provider formally defines it as immutable across all deliveries.

The pipeline therefore creates `immigrant_id` as a deterministic SHA-256 hash prefix from:

1. `raw_row_number`, the zero-based row position in the frozen raw extract.
2. `person_id`, the existing source identifier.

This guarantees row-level uniqueness within the immutable extract because `raw_row_number` is unique by construction. It is reproducible as long as the raw extract is version-controlled or otherwise frozen. It also avoids exposing the original `person_id` directly in downstream tables.

Duplicate diagnostics are not treated as grounds for automatic deletion. The pipeline reports:

| Check | Current result |
|---|---:|
| Total raw rows | 1,714,999 |
| `immigrant_id` duplicates | 0 |
| `person_id` duplicates | 0 |
| Exact duplicate rows excluding generated IDs | reported by `data/processed/cleaning_report.csv` |

Conflicting or repeated records should not be dropped without a documented institutional business key. If exact duplicates are later discovered, they should be flagged and reviewed. If conflicting duplicates are discovered, they should remain as separate row-level observations unless the data provider supplies a deduplication rule.

## 3. Filtering Aliyah Years 2023-2025

The years 2023, 2024, and 2025 are excluded before feature construction. The methodological reason is that these cohorts may have incomplete follow-up windows and may be affected by unusual short-term migration dynamics.

| Filtering step | Rows |
|---|---:|
| Before filtering | 1,714,999 |
| Removed: Aliyah year 2023 | 47,310 |
| Removed: Aliyah year 2024 | 32,732 |
| Removed: Aliyah year 2025 | 6,173 |
| Total removed | 86,215 |
| Remaining | 1,628,784 |

The cleaned file is written to `data/processed/immigrants_clean_pre_2023.csv`.

## 4. Country Standardization

All external joins must use ISO-3 country codes. Country names are not stable join keys because they vary by language, spelling, abbreviation, historical naming, and territorial status. ISO-3 is the required internal key because most macro datasets, including World Bank, UN, OECD-style data, and many research datasets, publish country-year panels using ISO-3166 alpha-3 codes.

The country layer was built from the filtered immigrant file `data/processed/immigrants_clean_pre_2023.csv`, not from the unfiltered raw extract. It extracts all unique `ארץ מוצא` values and writes one row per raw origin-country label to:

`data/mappings/origin_country_to_iso3.csv`

The matching procedure is reproducible:

1. Clean the raw Hebrew origin-country value using Unicode normalization, removal of Hebrew diacritics, apostrophe normalization, and whitespace normalization.
2. Load ISO-3166 alpha-2 to alpha-3 reference data from the macOS ISO country-code plist.
3. Generate Hebrew ISO country display names using CLDR-backed `Node.js Intl.DisplayNames(['he'], {type: 'region'})`.
4. Match only exact normalized Hebrew names automatically.
5. Leave non-exact values unmapped and flagged for manual review.

No country mappings are hard-coded inside Python code. Manual corrections, if approved, must be entered only in `data/mappings/origin_country_to_iso3.csv`, with `matching_method`, `match_confidence`, `manual_review_required`, and `notes` documenting the decision.

Required columns:

| Column | Meaning |
|---|---|
| `origin_country_raw` | exact origin-country value from the filtered immigrant extract |
| `origin_country_clean` | normalized comparison value |
| `origin_country_iso3` | ISO-3166 alpha-3 country code, blank until safely resolved |
| `matching_method` | automatic exact match, manual review, or later documented manual correction |
| `match_confidence` | confidence level in the mapping |
| `manual_review_required` | boolean gate for whether external feature merges are allowed |
| `notes` | explanation of source and unresolved ambiguity |

Current validation output:

| Metric | Value |
|---|---:|
| Unique origin-country values | 189 |
| Automatically matched by exact CLDR/ISO Hebrew name | 106 |
| Requiring manual review | 83 |
| Ambiguous duplicate reference-name matches | 0 |

Examples of automatic matches include `אוגנדה -> UGA`, `אוסטריה -> AUT`, `אוסטרליה -> AUS`, `אוקראינה -> UKR`, and `איטליה -> ITA`. Examples requiring review include abbreviations, spelling variants, historical entities, aggregates, or non-sovereign territories such as `ארה"ב`, `בריה"מ`, `גרמניה המזרחית`, `גרמניה המערבית`, `יוגוסלביה`, `צ'כוסלובקיה`, `שאר אסיה`, `אמריקה ואוקיאניה`, `יהודה ושומרון`, and `רצועת עזה וסיני`.

No external macro feature should be merged before this review layer is documented. If unresolved countries are allowed through without flags, GDP, passport, happiness, Jewish-community, and antisemitism features would have differential missingness driven by country-name artifacts rather than by genuine source coverage. After manual review, the pipeline allows external feature construction for resolved ISO-3 rows while preserving `country_standardization_unresolved` for rows that cannot be joined reliably.

### 4.1 Manual Review of Unmatched Origin-Country Values

The 83 values not matched automatically were reviewed in a dedicated mapping artifact:

`data/mappings/origin_country_manual_review_decisions.csv`

Those decisions were then materialized into `data/mappings/origin_country_to_iso3.csv`. The manual review did not add country mappings inside Python code. The code only applies the CSV decisions and validates their structure.

Each reviewed value was assigned one of the following categories:

| Review category | Rule |
|---|---|
| `direct_country_match` | A spelling variant, abbreviation, or ISO-recognized territory that can be assigned a defensible ISO-3 code. |
| `historical_country` | A dissolved or historical country label. These are not forced into modern states unless the label itself supports a direct historical-successor interpretation. |
| `aggregate_region` | A residual regional category such as "rest of Asia"; no single ISO-3 code is assigned. |
| `disputed_or_non_standard_area` | A territorial/non-standard area requiring a research-team policy before macro-country joins. |
| `unknown_or_unclear` | A missing, ambiguous, or underspecified label. |
| `data_quality_issue` | Reserved for future cases where the source value appears corrupted or internally inconsistent. |

Manual-review result:

| Metric | Labels | Immigrant rows | Percent of cleaned dataset |
|---|---:|---:|---:|
| Unresolved before review | 83 | 769,109 | 47.22% |
| Resolved to ISO-3 after review | 61 | 204,511 | 12.56% |
| Remaining unresolved | 22 | 564,598 | 34.66% |
| Historical countries left unresolved | 6 | 564,266 | 34.64% |
| Aggregate regions left unresolved | 9 | 241 | 0.01% |
| Non-standard areas left unresolved | 3 | 25 | 0.00% |
| Unknown/unclear values left unresolved | 4 | 66 | 0.00% |

The large unresolved share is driven mainly by `בריה"מ` (Soviet Union), with 562,002 immigrant records. This value is historically meaningful and should not be collapsed into Russia or any other successor state without an explicit allocation policy. Similar logic applies to `יוגוסלביה`, `צ'כוסלובקיה`, `גרמניה המזרחית`, `גרמניה המערבית`, and `ויטנאם הדרומית`.

Aggregate regions such as `שאר אסיה`, `שאר אפריקה`, and `שאר אירופה` remain unresolved because they do not identify a country. Disputed or non-standard areas such as `יהודה ושומרון`, `רצועת עזה וסיני`, and `רמת הגולן` remain unresolved because macro-country datasets do not provide a single neutral ISO-3 join key for them.

Recommendation for downstream feature generation: allow external features to be generated for rows with resolved `origin_country_iso3`, while setting a country-standardization missing flag for unresolved rows. This is preferable to blocking the entire dataset, because many countries are now reliably joinable. However, because unresolved rows represent 34.66% of the cleaned dataset and are highly concentrated in historical Soviet Union records, no full-cohort analysis using external macro features should proceed without a separate historical-country policy or a clear missingness/selection discussion.

A dedicated research-design assessment of historical-country handling is provided in `docs/historical_country_methodology_assessment.md`, with distribution output in `data/processed/historical_country_distribution_analysis.csv`.

A GDP-specific historical reconstruction proposal is provided in `docs/historical_gdp_reconstruction_methodology.md`, with source comparison in `data/processed/historical_gdp_source_comparison.csv` and feasibility analysis in `data/processed/historical_gdp_feasibility_analysis.csv`. This proposal does not overwrite the World Bank GDP feature table.

## 5. Shared Time-Alignment Rule

Do not automatically use the Aliyah year. For most pre-Aliyah features, same-year values may include information realized after migration. The recommended hierarchy is:

1. Rolling 3-year average over T-3, T-2, and T-1 for annually measured macro variables such as GDP and happiness. This reduces volatility and better approximates the context before the migration decision.
2. T-1 for variables that are measured annually and stable enough to avoid smoothing.
3. Nearest previous year for sparse survey or index sources, such as ADL or Jewish population estimates.

No future-year backfilling should be used for pre-Aliyah features.

## 6. Feature-by-Feature Methodology

### 6.1 Antisemitism Index in Country of Origin

**A. Feature definition.** Measures country-level antisemitic attitudes or incidents before Aliyah. The theoretical mechanism is a push factor: higher perceived hostility may influence migration urgency and may also shape the type of immigrant selected into Aliyah. Expected association with departure is ambiguous: stronger push may increase attachment to Israel, but trauma or weak voluntary selection may increase later instability. Limitations include ecological fallacy, survey timing, social desirability bias, and uneven country coverage.

Classification: social; identity/community; push factor.

**B. External data sources.** Best primary source: ADL Global 100, Anti-Defamation League, country-level antisemitic attitudes survey. Official source: https://global100.adl.org/. Relevant variable: percentage or index of adults agreeing with antisemitic stereotypes. Coverage is strongest around 2014 with selected updates rather than a complete annual panel. Academic credibility is moderate-high for descriptive country comparisons, but limited for annual causal inference.

Alternative/auxiliary source: official police hate-crime or antisemitic incident statistics where available. These are not globally comparable and should not be mixed into a single index without a documented harmonization model.

**C. Data preparation.** Store ADL data as `origin_iso3`, `year`, `antisemitism_index`, `source_name`. Use nearest previous year because ADL is sparse. Do not interpolate survey attitudes across long gaps unless a sensitivity analysis justifies it. Mark `antisemitism_source_gap_years`.

**D. Feature construction.** Table keys: `immigrant_id`, `origin_iso3`, `aliyah_year`. Source variables: ADL index value, survey year. Engineered value: `antisemitism_index`. Join by `origin_iso3` and selected source year less than Aliyah year.

**E. Validation checks.** Report join success rate, missing percentage, unmatched countries, gap between Aliyah year and survey year, country outliers, and top/bottom countries. Countries with no ADL coverage should remain missing, not imputed from region averages by default.

**F. Visualization strategy.** Use at most: distribution histogram of immigrant-weighted index; missingness bar by Aliyah decade; scatter of antisemitism versus departure rate only descriptively. Do not claim individual exposure or causality.

**G. Normalization recommendation.** Do not normalize now. Later, standard scaling is suitable if used in linear models. Rank transformation can be used in robustness checks because survey indices are ordinal-like and bounded.

**H. Slide explanation.** This feature approximates antisemitic climate in the immigrant's origin country before Aliyah using source-year ADL data. It is theoretically a push factor, but it is country-level and cannot prove what an individual immigrant personally experienced.

### 6.2 GDP per Capita of Origin Country

**A. Feature definition.** Measures origin-country economic development before Aliyah. Higher GDP may reduce economic push pressure, while lower GDP may indicate stronger economic incentives to migrate. Association with retention is ambiguous because immigrants from wealthier countries may have more feasible return options.

Classification: economic; push factor; control variable.

**B. External data sources.** Source: World Bank World Development Indicators, `NY.GDP.PCAP.PP.KD`, GDP per capita, PPP, constant 2021 international dollars. Official source: https://api.worldbank.org/v2/en/indicator/NY.GDP.PCAP.PP.KD?downloadformat=csv. Provider: World Bank. Raw ZIP downloaded on 2026-05-25 and stored unchanged at `data/raw/world_bank/API_NY.GDP.PCAP.PP.KD_DS2_en_csv.zip`; extracted working file is `data/gdp/API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1700.csv`. Download provenance is documented in `data/raw/world_bank/download_manifest.csv`.

PPP-adjusted GDP is preferable to nominal GDP because it better reflects domestic purchasing power and cross-country living standards. Constant international dollars also reduce inflation and exchange-rate distortions.

**C. Data preparation.** Convert World Bank wide format to long country-year format. Country joins use only `origin_country_iso3`. Historical unresolved countries such as USSR remain missing and are flagged; they are not mapped to successor states. Three time alignments were compared: Aliyah year, T-1, and rolling T-3 to T-1. The selected strategy is the rolling 3-year pre-Aliyah average because it uses only pre-migration information and reduces sensitivity to one-year macro volatility.

**D. Feature construction.** Built table: `data/features/gdp_pre_aliyah_features.csv`. Columns: `immigrant_id`, `origin_country`, `origin_country_iso3`, `aliyah_year`, `gdp_source_year_used`, `origin_gdp_per_capita_ppp`, `israel_gdp_per_capita_ppp`, `gdp_gap_absolute`, `gdp_gap_ratio`, `gdp_missing_flag`, `gdp_imputation_flag`, `country_standardization_unresolved`, and `quality_flag`.

**E. Validation checks.** Current output has 1,628,784 rows. Resolved ISO-3 rows: 1,064,186. Unresolved country rows: 564,598. GDP matched rows: 1,043,359. GDP missing rows: 585,425, or 35.94%. Israel GDP is available for all needed pre-Aliyah windows except Aliyah year 1990, where the strict pre-Aliyah window would require pre-1990 PPP values unavailable in the World Bank source. No imputation was performed.

**F. Visualization strategy.** Three visuals were produced under `outputs/figures/pre_aliyah_gdp/`: distribution of origin GDP per capita PPP, top/bottom 10 origin countries by median GDP, and GDP gap over Aliyah years for major resolved origin groups. Do not infer household income.

**G. Normalization recommendation.** Use log transformation before standard scaling. GDP is highly right-skewed.

**H. Slide explanation.** GDP per capita PPP captures origin-country living standards before Aliyah using World Bank data and a pre-migration rolling average. It is a contextual economic measure, not an individual income measure.

### 6.3 GDP Gap Between Origin Country and Israel

**A. Feature definition.** Measures the economic distance between Israel and the origin country before Aliyah. Two definitions should be retained initially:

Absolute gap: `Israel GDP per capita - origin GDP per capita`.

Relative ratio: `origin GDP per capita / Israel GDP per capita`.

The absolute gap is interpretable in international-dollar terms. The ratio is scale-free and easier to compare across periods.

Classification: economic; pull factor; control variable.

**B. External data sources.** Same World Bank PPP constant international-dollar GDP source as the GDP feature.

**C. Data preparation.** Construct origin GDP and Israel GDP using the same year strategy, then compute both gap measures. The same source and same transformation must be used for both countries.

**D. Feature construction.** GDP gap variables are stored in the same feature table as origin and Israel GDP: `data/features/gdp_pre_aliyah_features.csv`. `gdp_gap_absolute = israel_gdp_per_capita_ppp - origin_gdp_per_capita_ppp`; `gdp_gap_ratio = origin_gdp_per_capita_ppp / israel_gdp_per_capita_ppp`.

**E. Validation checks.** Verify Israel GDP exists for all eligible Aliyah years. Check negative absolute gaps for wealthy origin countries; these are plausible and should not be treated as errors.

**F. Visualization strategy.** Use histogram of absolute gap; scatter of origin GDP versus Israel GDP gap; line chart of median gap by Aliyah year. Do not interpret the gap as a wage offer.

**G. Normalization recommendation.** Log-like transformations are not directly appropriate for signed absolute gaps. Standard scaling or winsorization is preferable. Ratios may be log-transformed after confirming positive denominators.

**H. Slide explanation.** GDP gap compares the origin country's economic level with Israel's in the same pre-Aliyah period. Both absolute and relative versions are retained because they answer different economic questions.

### 6.4 Passport Strength of Origin Country

**A. Feature definition.** Measures international mobility rights associated with the origin passport. Stronger passports may make onward migration or return easier, potentially affecting retention.

Classification: mobility/institutional; control variable; potential pull-away factor.

**B. External data sources.** Staged source for 2006-2025: Henley Passport Index via the existing file `data/passport_power/henley_rank_by_year_2006_2025.csv`; official provider: Henley & Partners, https://www.henleyglobal.com/passport-index. Staged source for 1990-2005: DEMIG VISA, International Migration Institute, University of Oxford, version 1.4; project file `data/passport_power/demig/demig_passport_power_1990_2005.csv`. DEMIG citation in file: DEMIG (2015) DEMIG VISA, version 1.4, Full Edition.

**C. Data preparation.** Convert all country identifiers to ISO-3. Henley uses ISO-2 codes in the staged file, so an ISO-2 to ISO-3 mapping table is required. Use nearest previous year. Do not extrapolate pre-1990 or mix rank and visa-free count without naming the chosen measure.

**D. Feature construction.** Columns: `immigrant_id`, `origin_iso3`, `origin_country`, `aliyah_year`, `passport_strength`, `passport_strength_source`, `source_year_used`, missing flag.

**E. Validation checks.** Compare overlapping DEMIG/Henley years if both are available; check plausible range; report countries absent from either source.

**F. Visualization strategy.** Distribution of passport strength; mean passport strength by Aliyah year; missingness by origin country. Do not claim actual passport possession for every immigrant.

**G. Normalization recommendation.** Standard scaling is appropriate. Rank transformation can be used because passport indices are ordinal/comparative.

**H. Slide explanation.** Passport strength captures origin-country mobility rights before Aliyah. It may matter because easier international mobility can affect the feasibility of leaving Israel later.

### 6.5 Jewish Community Size in Origin Country

**A. Feature definition.** Measures the size of the Jewish population in the origin country before Aliyah. Larger communities may provide stronger diaspora infrastructure and reduce push pressure, but may also preserve return networks.

Classification: identity/community; demographic; push/control variable.

**B. External data sources.** Preferred source: DellaPergola / American Jewish Year Book world Jewish population estimates, or Berman Jewish DataBank tables where available: https://www.jewishdatabank.org/. Secondary sources such as Wikipedia HTML are not sufficient for the final academic pipeline unless traced to a citable underlying report.

**C. Data preparation.** Store as country-year estimates with clear source year. Use nearest previous estimate. Do not linearly interpolate across long intervals unless estimates are explicitly annual or methodologically comparable.

**D. Feature construction.** Columns: `immigrant_id`, `origin_iso3`, `origin_country`, `aliyah_year`, `jewish_population`, `source_year_used`, `jewish_population_source`, missing and quality flags.

**E. Validation checks.** Check missing countries, impossible negative values, extreme jumps between years, and comparison with total population.

**F. Visualization strategy.** Log-scale distribution; top-origin-country community sizes; missingness table. Do not infer individual religious observance or social integration.

**G. Normalization recommendation.** Log transform because community size is extremely skewed. Also consider per-capita Jewish share as a separate robustness feature, not a replacement.

**H. Slide explanation.** This feature measures the estimated size of the Jewish community in the origin country before migration, capturing diaspora-community context rather than individual identity.

### 6.6 Happiness Index in Origin Country

**A. Feature definition.** Measures country-level subjective well-being. Lower happiness may represent broader social and institutional dissatisfaction.

Classification: social/economic; push factor; control variable.

**B. External data sources.** Preferred source: World Happiness Report / Gallup World Poll country-year ladder score. Official source: https://worldhappiness.report/. Relevant variable: life ladder or ladder score. Coverage starts in the mid-2000s and is not complete for every country-year.

**C. Data preparation.** Use `origin_iso3`, `year`, `happiness_score`. Use rolling T-3 to T-1 where available. Do not impute backwards to the 1990s unless explicitly limiting the feature to later cohorts or using a documented historical source.

**D. Feature construction.** Columns: `immigrant_id`, `origin_iso3`, `origin_country`, `aliyah_year`, `happiness_score`, `source_year_used`, `source_year_count`, missing flag.

**E. Validation checks.** Range checks, missing share by year, country coverage, and correlation with GDP.

**F. Visualization strategy.** Distribution; missingness over Aliyah years; scatter with GDP. Do not claim individual happiness.

**G. Normalization recommendation.** Standard scaling is usually sufficient because the score is bounded and less skewed than GDP.

**H. Slide explanation.** Happiness approximates broad quality of life in the origin country before Aliyah. It is contextual and ecological, not an individual attitude measure.

### 6.7 Share or Probability of Non-Jewish Population in Origin Country

**A. Feature definition.** Measures the non-Jewish share of the origin-country population: `1 - Jewish population / total population`. This captures majority/minority demographic context, not an individual's Jewish status.

Classification: demographic; social context; control variable.

**B. External data sources.** Jewish population source as above plus World Bank `SP.POP.TOTL`, total population. Official source: https://data.worldbank.org/indicator/SP.POP.TOTL. Provider: World Bank / UN Population Division inputs.

**C. Data preparation.** Align Jewish population and total population to the same source year when possible. If not possible, use nearest previous year for each and record source years separately.

**D. Feature construction.** Columns: `immigrant_id`, `origin_iso3`, `origin_country`, `aliyah_year`, `jewish_population`, `total_population`, `non_jewish_population_share`, source-year fields, missing flag.

**E. Validation checks.** Ensure share is between 0 and 1. Flag cases where Jewish population exceeds total population. Report missing total population and missing Jewish population separately.

**F. Visualization strategy.** Distribution near one should be expected; use transformed Jewish share or log Jewish population for readability; missingness by country. Do not interpret as individual probability without acknowledging selection into Aliyah.

**G. Normalization recommendation.** Because the non-Jewish share will be compressed near 1, use Jewish share or log Jewish population in robustness checks. Standard scaling may be numerically valid but substantively weak.

**H. Slide explanation.** This feature captures demographic context in the origin country by comparing Jewish population estimates with total population. It should be interpreted cautiously because immigrants are not random draws from the full country population.

### 6.8 Family-Cell Type

**A. Feature definition.** Measures family migration unit type from the immigrant extract, for example single, couple, older single, single parent, or larger household. Family structure may affect retention through social support, dependency, housing needs, and integration constraints.

Classification: demographic; control variable.

**B. External data sources.** No external source. The variable is internal to the immigrant extract.

**C. Data preparation.** Preserve the source categories rather than collapsing them prematurely. Missing values are flagged. Any future grouping must be documented in a mapping table.

**D. Feature construction.** Built table: `data/features/family_cell_type.csv`. Columns: `immigrant_id`, `origin_country_code_raw`, `origin_country`, `aliyah_year`, `family_cell_type`, `family_cell_type_missing`.

**E. Validation checks.** Current post-filter rows: 1,628,784. Check category counts, missing count, and consistency by Aliyah year.

**F. Visualization strategy.** Bar chart of category counts; stacked category share by Aliyah year or decade. Do not overclaim household composition beyond the administrative category.

**G. Normalization recommendation.** No numeric normalization. Later modeling should use one-hot encoding or target-safe categorical encoding depending on model design.

**H. Slide explanation.** Family-cell type captures the immigrant's administrative family unit at Aliyah and is retained as a demographic control because migration and retention decisions often occur at the family level.

## 7. External-Source Inventory

| Source | Provider | Variables | Years | Coverage | Link | Main limitations |
|---|---|---|---|---|---|---|
| World Development Indicators, `NY.GDP.PCAP.PP.KD` | World Bank | GDP per capita PPP, constant international dollars | 1990+ for many countries | broad global | https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD | missing countries/years; national average only |
| World Development Indicators, `SP.POP.TOTL` | World Bank / UN inputs | total population | 1960+ for many countries | broad global | https://data.worldbank.org/indicator/SP.POP.TOTL | country definitions may change |
| Henley Passport Index | Henley & Partners | visa-free destination count/rank | staged 2006-2025 | broad global | https://www.henleyglobal.com/passport-index | measures passport rights, not actual citizenship held |
| DEMIG VISA | International Migration Institute, University of Oxford | visa policy / derived passport power | staged 1990-2005 | broad but source-dependent | https://www.migrationdeterminants.eu/data/ | older data and construction differences |
| ADL Global 100 | Anti-Defamation League | antisemitic attitudes index | sparse survey years | selected countries | https://global100.adl.org/ | not annual; survey comparability limitations |
| World Happiness Report | WHR / Gallup World Poll | life ladder / happiness score | mid-2000s+ | broad but incomplete | https://worldhappiness.report/ | missing earlier years; ecological measure |
| World Jewish population estimates | DellaPergola / Jewish DataBank / American Jewish Year Book | Jewish population by country | periodic | country-level | https://www.jewishdatabank.org/ | periodic estimates; definitional differences |
| Origin-country ISO crosswalk | Data provider or official CBS/ISO mapping | source country code to ISO-3 | extract-specific | all origin codes | to be supplied | cannot be inferred safely from Hebrew names alone |

## 8. Validation Strategy

For every feature table, produce a validation report with:

| Check | Required output |
|---|---|
| Row count | equals cleaned immigrant row count unless intentionally restricted |
| Key uniqueness | `immigrant_id` unique |
| Join success | percent non-missing engineered value |
| Missingness | missing percent overall, by Aliyah year, by origin country |
| Unmatched countries | raw country code/name and count |
| Uncovered years | Aliyah years lacking previous source data |
| Source-year lag | distribution of Aliyah year minus source year |
| Outliers | min, max, selected quantiles |
| Sanity checks | known countries and plausible ranges |

## 9. Visualization Strategy

Each feature should have only 2-3 visuals. Recommended common set:

1. Distribution of the engineered feature, using log scale where substantively needed.
2. Missingness or source coverage by Aliyah year/country.
3. One diagnostic relationship, such as GDP versus happiness, only when it answers a methodological question.

Avoid decorative graphics, maps without clear purpose, and visuals that imply individual-level exposure from country-level data.

## 10. Correlation and Multicollinearity Risk

GDP, passport strength, happiness, and any future employment score are likely correlated because they all partly reflect national development and institutional quality. High correlation should not automatically lead to feature deletion.

Conceptual overlap:

| Variable | Concept |
|---|---|
| GDP | material living standards |
| Passport strength | international mobility rights and geopolitical standing |
| Happiness | subjective/social well-being |
| Employment score, if later added | labor-market opportunity |

These should remain at the feature-engineering stage because they represent different theoretical mechanisms. Later modeling should report correlation matrices, variance inflation factors for linear specifications, and robustness checks that remove or combine highly correlated constructs.

## 11. Selection Bias and Ecological Fallacy

These features describe origin countries, not individual immigrants. Immigrants are not representative samples of the origin-country population. For example, country GDP is not the immigrant's income, happiness is not the immigrant's subjective well-being, and non-Jewish population share is not the immigrant's probability of being Jewish.

Selection into Aliyah can be correlated with education, ideology, community ties, socioeconomic status, and exposure to antisemitism. Therefore, these variables should be described as contextual pre-Aliyah covariates, not causal measures of personal circumstances.

## 12. Reproducibility and File Structure

Recommended project structure:

```text
config/
  pre_aliyah_sources.yaml
data/
  unified_dataset.csv
  mappings/
    origin_country_to_iso3.csv
    origin_country_manual_review_decisions.csv
    iso2_iso3_crosswalk.csv
  processed/
    immigrants_clean_pre_2023.csv
    cleaning_report.csv
    country_crosswalk_validation_report.csv
    country_crosswalk_manual_review_summary.csv
    gdp_feature_validation_report.csv
    country_crosswalk_unmatched_values.csv
    country_crosswalk_examples.csv
    pipeline_results.json
  features/
    family_cell_type.csv
    gdp_pre_aliyah_features.csv
    passport_strength.csv
    jewish_community_size.csv
    happiness_index.csv
    antisemitism_index.csv
    non_jewish_population_share.csv
docs/
  pre_aliyah_feature_engineering_methodology.md
src/
  build_country_crosswalk.py
  apply_country_manual_review.py
  write_country_manual_review_summary.py
  build_gdp_pre_aliyah_features.py
  pre_aliyah_pipeline.py
```

Run:

```bash
python3 src/build_country_crosswalk.py
python3 src/apply_country_manual_review.py
python3 src/write_country_manual_review_summary.py
python3 src/build_gdp_pre_aliyah_features.py
python3 src/pre_aliyah_pipeline.py
```

The pipeline is deliberately source-strict. If a required external file or official mapping table is absent, it writes the features that can be built defensibly and reports the blocked components rather than filling values with hidden assumptions.
