# Passport Strength / Global Mobility Feature Methodology Plan

Status: methodology proposal only. No production feature table has been built yet.

## Research Question

Did immigrants from countries with stronger passports exhibit higher departure tendencies from Israel?

The feature is intended to represent origin-country global mobility before or during the migration decision period. Conceptually, stronger passports may proxy access to alternative destinations, ease of re-emigration, international integration, and the feasibility of leaving Israel for a third country or returning to a high-mobility origin context.

## Source Evaluation

| Source | Historical coverage | Reproducibility | Country coverage | Historical-country support | Transparency | Assessment |
|---|---:|---|---|---|---|---|
| DEMIG VISA / IATA TIM | 1973-2013 in the full workbook | Strong: local Excel workbook and public documentation | 237 nationalities, 214 destination countries | Strongest option. Explicitly accounts for country creation, unification, and dissolution by leaving cells blank when entities did not exist | Strong academic documentation; binary bilateral visa/exit-permit coding | Best source for 1990-2005 and historical entities |
| Henley Passport Index | Local tidy dataset covers 2006-2025 | Good for local reproducibility; source-backed CSV already stored | 199 passports, 227 destinations in current Henley description | Limited for dissolved historical entities | Transparent high-level method; score is destination access without prior visa | Best source for 2006-2022 modern-country coverage |
| Arton Capital Passport Index | Created in 2014; current/real-time orientation | Weaker for historical reproducibility | Broad current coverage | Limited historical support | Uses proprietary research plus public/government sources | Useful contextual source, not ideal for longitudinal thesis feature |
| Other web passport rankings | Usually current-year snapshots | Weak | Varies | Weak | Mixed | Not recommended for academic longitudinal feature |

Recommendation: use a source-transparent hybrid:

- `DEMIG VISA / IATA TIM` for 1990-2005.
- `Henley Passport Index / IATA` for 2006-2022.

Do not silently treat the two source families as identical. Keep `passport_strength_source`, `source_year_used`, and source-family flags in the feature table. For descriptive visualization, raw destination-access counts are interpretable. For modeling or multi-feature comparison, include source-period sensitivity checks or source controls.

Sources checked:

- DEMIG VISA documentation: https://www.migrationinstitute.org/data/demig-data/demig-visa-data
- Henley Passport Index: https://www.henleyglobal.com/passport-index
- Arton Capital Passport Index: https://www.artoncapital.com/passport-index/

## Historical Feasibility

Historical entities must not be automatically mapped to modern successor states.

DEMIG full workbook feasibility check:

| Historical nationality | DEMIG row exists | Valid observed years in checked window | Methodological decision |
|---|---:|---|---|
| USSR | Yes | Non-missing through 1992; blank afterward | Use direct DEMIG USSR rows only when non-missing. Do not map to Russia. |
| Yugoslavia | Yes | Non-missing through 1999 in checked output; blank afterward | Use direct DEMIG Yugoslavia rows only when non-missing. Do not map to Serbia/Croatia/etc. |
| Czechoslovakia | Yes | Non-missing through 1993; blank afterward | Use direct DEMIG Czechoslovakia rows only when non-missing. Do not map to Czechia/Slovakia. |
| East Germany | Yes | Non-missing through 1990; blank afterward | Use direct DEMIG German Democratic Republic rows when the immigrant origin label is explicit. |
| West Germany | Yes | Non-missing through 1992 in checked output; blank afterward | Use direct DEMIG German Federal Republic rows when the immigrant origin label is explicit. |

This is academically defensible because DEMIG explicitly preserves country-configuration changes. Blank years after dissolution should remain missing, not filled.

Preliminary historical-country impact from the immigrant file:

- Historical-origin rows checked: `564,260`.
- Former USSR rows: `562,002`.
- Existing pre-aggregated DEMIG CSV currently misses these because it only contains ISO3 modern-country rows.
- Production implementation should derive historical passport scores from `demig_visa_full_edition.xlsx`, not only from the pre-aggregated modern ISO3 CSV.

## Feature Schema Proposal

Target file after approval:

`data/features/passport_strength_pre_aliyah.csv`

Recommended columns:

| Column | Meaning |
|---|---|
| `immigrant_id` | Stable immigrant row ID |
| `origin_country` | Original cleaned origin-country label |
| `origin_country_iso3` | ISO3 for modern-country joins where available |
| `aliyah_year` | Aliyah year |
| `passport_strength_score` | Count of accessible destinations according to source family |
| `passport_strength_source` | `DEMIG VISA / IATA TIM` or `Henley Passport Index / IATA` |
| `source_year_used` | Year used for passport score |
| `source_year_strategy` | Recommended primary value: `aliyah_year` |
| `historical_entity_flag` | True for USSR/Yugoslavia/Czechoslovakia/East-West Germany labels |
| `historical_entity_source_name` | DEMIG nationality label when historical score is used |
| `country_mapping_status` | Existing country-crosswalk mapping status |
| `missing_flag` | True if no source-valid passport score is available |
| `missing_reason` | Example: unresolved country, no source year, historical entity after dissolution, source country absent |
| `imputation_flag` | Always False for primary feature |

No statistical imputation should be used.

## Year Alignment

Recommended primary alignment: `aliyah_year`.

Rationale:

- DEMIG reflects January visa conditions for each year, which is a reasonable pre/during-migration condition for that Aliyah year.
- Henley is annual and source-backed from 2006 onward in the local file.
- `aliyah_year` maximizes historical coverage and avoids creating artificial missingness at the start of each source family.

Sensitivity alignment:

- `t_minus_1` can be evaluated later as a robustness check.
- Rolling averages are not recommended as primary because visa regimes are policy states, not macroeconomic levels; smoothing could blur meaningful legal changes.

## Preliminary Coverage Check

This was a non-production feasibility join using:

- existing modern DEMIG aggregate for 1990-2005,
- Henley data for 2006-2022,
- existing origin-country ISO3 crosswalk,
- no historical-entity reconstruction yet.

| Metric | Value |
|---|---:|
| Immigrant rows | 1,628,784 |
| Matched rows | 1,057,193 |
| Missing rows | 571,591 |
| Coverage | 64.91% |
| Departure rate among matched rows | 20.86% |
| Departure rate among missing rows | 13.25% |

Coverage by source:

| Source | Rows | Year range | Departure rate |
|---|---:|---:|---:|
| DEMIG VISA / IATA TIM | 594,054 | 1990-2005 | 17.22% |
| Henley Passport Index / IATA via TidyTuesday | 463,139 | 2006-2022 | 25.53% |

Top missing reason in the preliminary join is historical-country handling:

- Former USSR alone accounts for `562,002` missing rows.
- This is expected because the modern ISO3 aggregate does not include historical DEMIG nationalities.
- The production implementation should reconstruct historical DEMIG scores directly from the full workbook where the historical nationality and year are valid.

## Validation Strategy

Required validation reports after implementation:

1. Coverage report:
   - total immigrant rows
   - matched rows
   - missing rows
   - coverage percentage
   - coverage by source family
   - coverage by Aliyah period

2. Historical-country report:
   - rows for USSR, Yugoslavia, Czechoslovakia, East Germany, West Germany
   - direct DEMIG historical matches
   - rows left missing because the entity no longer existed in DEMIG for that source year
   - explicit confirmation that no successor-state proxy mapping was used

3. Join-integrity report:
   - duplicate immigrant IDs
   - duplicate source country-year keys
   - unmatched origin-country labels
   - unresolved country mappings

4. Score-validity report:
   - min/max passport scores by source and year
   - invalid negative values
   - impossible values exceeding available destination count
   - missing source-year values

5. Source-consistency report:
   - DEMIG rows use DEMIG-derived scores
   - Henley rows use Henley-derived scores
   - no hidden source blending

Suggested outputs after approval:

- `data/processed/passport_strength_validation_report.csv`
- `data/processed/passport_strength_historical_coverage.csv`
- `docs/passport_strength_feature_summary.md`

## Interpretation Framework

Passport strength captures legal and practical mobility opportunity, not individual income or motivation. It may relate to departure from Israel because stronger passports can lower the friction of onward migration, make alternative destinations more accessible, and reflect stronger international integration of the origin country.

Possible mechanisms:

- Easier travel to third countries.
- Stronger global networks and recognition.
- Greater labor-market transferability.
- More realistic outside options if integration in Israel is difficult.
- Ability to test opportunities abroad without high visa barriers.

Do not overclaim:

- Passport strength does not cause departure by itself.
- It is country-level context, not an individual-level capacity measure.
- It may proxy GDP, diplomatic ties, region, EU membership, conflict, education, or migration networks.
- It does not measure whether the immigrant retained the origin passport after Aliyah.

## GDP Correlation Check

Preliminary correlations on rows matched to the proposed modern-source passport feature and existing GDP features:

| GDP feature | N | Pearson | Spearman | Interpretation |
|---|---:|---:|---:|---|
| Raw origin GDP | 1,038,202 | 0.7898 | 0.7416 | High correlation; substantial overlap with economic development |
| GDP-gap ratio | 1,038,202 | 0.6743 | 0.6626 | Moderate-high correlation; related but not identical |
| GDP-gap absolute | 1,038,202 | -0.6228 | -0.5496 | Moderate-high inverse relationship |

Assessment:

- Multicollinearity risk is real if passport strength and GDP enter the same predictive or regression model.
- Redundancy risk is moderate to high, especially with raw GDP.
- The feature may still add interpretive value because it measures legal mobility/access rather than economic output.
- Presentation should frame passport strength as a mobility-opportunity feature that complements GDP, not as a purely independent dimension.

After production historical reconstruction, repeat the correlation analysis on the final matched cohort.

## Visualization Strategy

Do not create final visuals until the methodology and production feature are approved.

Recommended chart candidates:

1. Departure rate by passport-strength level:
   - X-axis: Low / Medium / High passport strength using source-transparent, human-readable bands.
   - Y-axis: departure rate.
   - Best for answering the core research question directly.

2. Median passport strength by outcome:
   - Two bars: stayed vs left.
   - Shows whether leavers came from stronger-passport origins.
   - Very simple, but less explanatory than grouped departure rates.

3. Passport strength and GDP complement chart:
   - A compact 2x2 grouping: high/low passport strength crossed with high/low GDP or GDP-gap.
   - Useful only if correlation concerns are central to the thesis discussion.
   - More complex; keep as backup, not main slide.

Primary recommendation: use chart 1 for presentation if the final feature passes coverage and historical validation.

## Recommended Implementation Plan

1. Build source loaders:
   - DEMIG full workbook parser for modern and historical nationalities.
   - Henley local CSV parser for 2006-2022.

2. Build transparent country mapping:
   - Modern origins join via existing ISO3 crosswalk.
   - Historical origins join through explicit DEMIG nationality labels.
   - No successor-state proxy mapping.

3. Create `passport_strength_pre_aliyah.csv` with `aliyah_year` alignment.

4. Generate validation reports listed above.

5. Repeat GDP correlation analysis on the final matched cohort.

6. Return to visualization selection only after reviewing coverage, historical missingness, and correlation results.
