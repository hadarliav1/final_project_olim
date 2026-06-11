# Historical-Country Methodology Assessment

Scope: this memo evaluates how unresolved historical geopolitical entities should be treated before generating pre-Aliyah macro features. It does not implement a final mapping policy and does not force historical entities into modern ISO-3 countries.

Inputs:

- `data/mappings/origin_country_to_iso3.csv`
- `data/processed/immigrants_clean_pre_2023.csv`
- `data/processed/historical_country_distribution_analysis.csv`

## 1. Quantitative Importance

The unresolved historical-country values are not equally important. The methodological problem is dominated by `בריה"מ` (USSR).

| Historical label | Rows | Percent of cleaned dataset | First year | Last year | Main concentration |
|---|---:|---:|---:|---:|---|
| `בריה"מ` | 562,002 | 34.50% | 1990 | 2022 | 1990-1992: 69.65% of USSR-labeled rows |
| `יוגוסלביה` | 1,954 | 0.12% | 1990 | 2021 | 1992-1994: 59.26% |
| `צ'כוסלובקיה` | 272 | 0.02% | 1990 | 2009 | 1991-1993: 38.97% |
| `גרמניה המערבית` | 28 | 0.00% | 1996 | 2002 | 1997-1999: 82.14% |
| `ויטנאם הדרומית` | 6 | 0.00% | 2009 | 2016 | 2009-2011: 83.33% |
| `גרמניה המזרחית` | 4 | 0.00% | 1996 | 2006 | 2004-2006: 100.00% |

The detailed per-year distribution is stored in:

`data/processed/historical_country_distribution_analysis.csv`

The USSR label alone affects more than one-third of the full cleaned dataset. Therefore, any country-level macro-feature strategy that leaves USSR rows missing, maps them to Russia, or excludes them will materially change the analytic sample and the interpretation of the model.

## 2. Methodological Strategies

### A. Leave Historical Countries Unresolved

Description: keep `origin_country_iso3` blank and mark external macro features as missing for these rows.

Advantages:

- Avoids false precision.
- Preserves historical integrity.
- Fully reproducible and transparent.
- Does not imply that USSR equals Russia, Yugoslavia equals Serbia, or Czechoslovakia equals Czechia.

Disadvantages:

- For USSR, this creates massive missingness: 562,002 rows, 34.50% of the cleaned dataset.
- Macro-feature missingness would be strongly structured by cohort and origin, not random.
- Later predictive models could learn a missingness pattern rather than a substantive macro effect.

Statistical consequences:

- Complete-case analyses would be severely biased.
- Missing-indicator methods may partially preserve the cohort but turn historical-country status into a proxy variable.
- Imputation from modern countries would be inappropriate without additional information.

Bias implications:

- Excluding unresolved rows would disproportionately remove the 1990s former-Soviet immigration wave.
- This would distort the project because that wave is central to modern Israeli immigration history.

Assessment: defensible only as a temporary baseline and as a sensitivity analysis, not as the main strategy for all macro features.

### B. Map to a Successor Country

Examples:

- USSR -> Russia
- Yugoslavia -> Serbia
- Czechoslovakia -> Czechia
- East/West Germany -> Germany

Advantages:

- Maximizes apparent ISO-3 coverage.
- Makes standard World Bank, passport, happiness, and other country-year data easy to merge.
- Simple to explain computationally.

Disadvantages:

- Historically invalid for multi-republic states.
- Creates serious measurement error: USSR included Russia, Ukraine, Belarus, Moldova, Baltic states, Central Asian republics, Caucasus republics, and others.
- Risks ideological and geopolitical bias by treating the dominant successor state as the whole historical polity.
- Particularly problematic for Jewish-community size, antisemitism, and migration push factors, which varied greatly across Soviet republics.

Feature-specific distortion:

| Feature | Distortion if USSR -> Russia |
|---|---|
| GDP | Russian GDP would not represent Ukraine, Uzbekistan, Moldova, Georgia, Baltic states, or Central Asia. |
| Passport strength | Soviet citizenship/passport context differs from modern Russian passport rights. |
| Happiness | Modern or post-1991 Russian well-being measures do not represent Soviet republic conditions at migration. |
| Antisemitism | Antisemitism and Jewish social position varied across republics and cities. |
| Jewish community size | Soviet Jewish population was distributed across multiple republics, especially Russia, Ukraine, Belarus, Moldova, and the Baltics. |

Assessment: not recommended as a main policy. It may be used only as an explicitly labeled robustness stress test, never as the primary mapping.

### C. Infer Successor Country from Other Variables

Potential predictors:

- city or locality of birth/origin, if available;
- language;
- ethnicity/nationality;
- internal administrative origin subcodes;
- source file metadata;
- year of Aliyah;
- occupation or education fields.

Feasibility in current extract:

- The available cleaned dataset has broad origin labels, Aliyah year, birth year, gender, family type, profession fields, and source file.
- It does not currently include city, republic, district, language, ethnicity, or last residence.
- Profession and family type are not valid proxies for Soviet republic of origin.

Risks:

- Leakage risk is low for pre-Aliyah variables if only pre-Aliyah fields are used, but inferential leakage can occur if post-Aliyah or outcome-related variables are introduced.
- Ethical risk arises if ethnicity/language is used to infer national origin without clear consent or documentation.
- Reproducibility risk is high unless the rule is deterministic, source-backed, and validated.

Assessment: not currently feasible. It could become feasible only if an official source variable identifies Soviet republic, city of origin, or last country of residence.

### D. Create Historical Macro-Features Directly

Description: treat USSR, Yugoslavia, Czechoslovakia, East Germany, and West Germany as historical units and attach historical macro indicators for those units and years.

Potential sources and precedents:

- Historical state-system datasets such as Correlates of War State System Membership, which records states, country codes, and membership dates since 1816.
- Gleditsch-Ward independent-state lists, commonly used in political science for historical country-year panels.
- Maddison Project Database for historical GDP and population estimates.
- Specialized historical demography sources for Soviet republics or Jewish population.

Advantages:

- Best respects historical measurement validity.
- Avoids forcing dissolved states into modern successor countries.
- Enables macro context for large historical cohorts.

Disadvantages:

- Coverage differs by feature. GDP may be possible; happiness, passport strength, and ADL-style antisemitism are unlikely to exist in comparable historical form.
- Historical estimates may not be compatible with World Bank WDI definitions.
- Soviet-level averages still hide republic-level heterogeneity.
- Requires careful source inventory and separate methodology for each historical feature.

Assessment: academically strongest for GDP-style historical economic features where reputable sources exist. Not uniformly feasible for all requested macro features.

### E. Create Dedicated Historical-Country Categories

Description: keep `origin_country_iso3` unresolved for country-year macro joins, but add a separate categorical variable such as `origin_country_historical_group = USSR_historical`.

Advantages:

- Statistically safer than false country mapping.
- Preserves the historical cohort in later models.
- Highly interpretable: the group represents the administrative origin label in the immigrant extract.
- Avoids losing one-third of the data.

Disadvantages:

- Does not provide GDP, passport, happiness, antisemitism, or Jewish-community values.
- Group effects may absorb many unobserved historical and cohort factors.
- Less granular than republic-level origin.

Assessment: recommended as a core design component. It should be paired with historical macro-feature construction where feasible.

## 3. Comparison Table

| Strategy | Reproducibility | Interpretability | Historical validity | Statistical bias | Feasibility | Recommendation |
|---|---|---|---|---|---|---|
| Leave unresolved | High | High for missingness, low for macro interpretation | High | High if complete-case analysis is used | High | Baseline only; keep flags |
| Map to successor country | High computationally | Superficially simple | Low for multi-state entities | High measurement-error risk | High | Not recommended except robustness stress test |
| Infer from other variables | Depends on source variables | Medium | Potentially high if city/republic exists | Medium to high if proxies are weak | Currently low | Do not use with current data |
| Historical macro-features | Medium | High if documented per source | High | Lower than successor mapping, but source-dependent | Medium for GDP, low for several social indices | Best for feasible features |
| Dedicated historical categories | High | High | High | Lower than exclusion; does not solve macro missingness | High | Recommended core policy |

## 4. Recommended Academic Strategy

Recommended policy before external macro-feature generation:

1. Do not map unresolved historical countries to modern successor ISO-3 countries as the main policy.
2. Preserve the historical label and create a dedicated historical group indicator for later analysis.
3. Generate standard external country-year features only for rows with defensible ISO-3 mappings.
4. For unresolved historical countries, set macro-feature missingness flags explicitly.
5. For GDP only, evaluate a separate historical macro-feature source, such as Maddison-style historical GDP, before deciding whether a historical GDP feature can be constructed.
6. Treat all analyses involving macro features as requiring a cohort/missingness sensitivity section, especially for USSR.

This is the strongest academic strategy because it prioritizes measurement validity over maximizing matched rows. It is reproducible, defensible, and transparent about the limitations of country-year macro joins.

## 5. Dedicated USSR Assessment

USSR is uniquely problematic because it is both substantively important and quantitatively large.

Current dataset facts:

- `בריה"מ` rows: 562,002.
- Share of cleaned dataset: 34.50%.
- First observed Aliyah year: 1990.
- Last observed Aliyah year: 2022.
- Peak 3-year window: 1990-1992.
- Share in 1990-1992: 69.65% of USSR-labeled rows.
- Rows in 1990-1995: 561,139, or 99.85% of USSR-labeled rows.

Why USSR -> Russia is misleading:

- The Soviet Union was a multi-republic state, not Russia alone.
- Jewish populations and migration origins were heavily distributed across multiple republics.
- Economic, social, antisemitic, and community conditions varied across republics and cities.
- The Soviet Union collapsed in 1991, precisely during the main migration wave in the data.
- Mapping all USSR rows to Russia would convert a historical administrative label into a modern national label.

Potential bias by feature:

| Feature | USSR-specific risk |
|---|---|
| GDP | Soviet-level GDP, Russian GDP, and republic-level GDP answer different questions. Russia is not a valid proxy for all Soviet-origin immigrants. |
| GDP gap | The gap to Israel would be distorted if the origin value is Russia-only or post-Soviet. |
| Passport strength | Soviet exit/mobility conditions were historically distinct from modern Russian passport strength. |
| Happiness | Standard World Happiness data do not cover Soviet subjective well-being in a comparable form. |
| Antisemitism | Soviet antisemitism was institutional, social, and regionally heterogeneous; modern country values are not a clean proxy. |
| Jewish community size | USSR-level Jewish population is meaningful, but successor-country Jewish populations require republic-level origin information. |

Excluding USSR rows is not acceptable as a default because it would remove more than one-third of the cleaned dataset and nearly the entire early-1990s mass migration wave. That would create severe selection bias and make the project less representative of modern Aliyah.

Recommended USSR treatment:

- Keep USSR as `USSR_historical` or equivalent historical group.
- Do not assign `RUS` as the default ISO-3 code.
- For standard external macro features, leave values missing with an explicit historical-country missing flag.
- Investigate historical Soviet-level GDP separately as an optional, feature-specific extension.
- Present all macro-feature results with and without unresolved historical-country rows as a robustness/sensitivity comparison.

## 6. Literature and Precedent Review

Historical country handling is a known panel-data harmonization issue. Political science datasets commonly avoid forcing historical states into current ISO codes by using state-system identifiers with membership dates. The Correlates of War State System Membership data records state membership, country codes, abbreviations, and entry/exit dates from 1816 onward. Gleditsch and Ward's independent-state list is another widely used historical state framework in international-relations research.

Economic-history work often uses historical GDP sources rather than modern World Bank country codes for dissolved states. The Maddison Project Database is a standard long-run GDP/population source and is more suitable than WDI for historical macroeconomic measurement. However, Maddison-style historical GDP is not a drop-in replacement for all modern macro features.

Country-code tooling also reflects the problem: packages such as `countrycode` support multiple code systems, including COW and ISO, but conversion from historical codes to modern ISO is not conceptually neutral. A successful conversion does not by itself solve measurement validity.

In Soviet/post-Soviet Israeli migration studies, the migration stream is commonly treated as "Former Soviet Union" or "FSU" rather than collapsed into Russia. This supports treating USSR-origin immigrants as a historically meaningful cohort, not as Russian-origin immigrants by default.

Useful methodological references:

- Correlates of War State System Membership: https://correlatesofwar.org/data-sets/state-system-membership/
- Gleditsch and Ward independent-state list reference: https://repository.essex.ac.uk/10147/
- `countrycode` package code-system documentation: https://www.rdocumentation.org/packages/countrycode/versions/0.2/topics/countrycode
- Maddison Project Database 2023: https://www.dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/INZBF2
- NBER discussion of Israel's 1990s FSU immigration wave: https://www.nber.org/papers/w23210
- Israel Democracy Institute overview of CIS/FSU immigration scale: https://en.idi.org.il/articles/6200

## 7. Bottom-Line Recommendation

The academically defensible approach is a hybrid policy:

1. Keep historical geopolitical entities unresolved in ISO-3 unless there is a one-to-one defensible successor rule.
2. Create historical-country group variables for modeling and descriptive analysis.
3. Generate standard macro features only for ISO-resolved rows.
4. For USSR and other unresolved historical entities, use missing flags and conduct sensitivity analysis.
5. Explore historical macro-feature construction separately, feature by feature, rather than applying one universal country-mapping rule.

This policy avoids false precision, protects the validity of macro-feature measurement, and keeps the largest historical cohort visible rather than silently distorting or dropping it.
