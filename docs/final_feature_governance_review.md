# Final Pre-Aliyah Feature Governance Review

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

| master_dataset_path | total_rows | unique_immigrant_ids | duplicate_immigrant_ids | feature_column | missing_rows | missing_flag_column | missing_flag_true_rows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| data/processed/master_pre_aliyah_feature_dataset.csv | 1,628,784 | 1,628,784 | 0 | gdp_origin_ppp | 21,197 | gdp_missing_flag | 21,197 |
| data/processed/master_pre_aliyah_feature_dataset.csv | 1,628,784 | 1,628,784 | 0 | gdp_gap_ratio | 21,197 | gdp_gap_missing_flag | 21,197 |
| data/processed/master_pre_aliyah_feature_dataset.csv | 1,628,784 | 1,628,784 | 0 | jewish_population_log | 5,470 | jewish_community_missing_flag | 5,470 |
| data/processed/master_pre_aliyah_feature_dataset.csv | 1,628,784 | 1,628,784 | 0 | passport_strength_score | 179,909 | passport_strength_missing_flag | 179,909 |
| data/processed/master_pre_aliyah_feature_dataset.csv | 1,628,784 | 1,628,784 | 0 | antisemitism_score | 3,664 | antisemitism_missing_flag | 3,664 |

## 6. Redundancy Findings

| feature_a | feature_b | n | pearson | spearman |
| --- | --- | --- | --- | --- |
| GDP per capita PPP | GDP Gap ratio | 1,607,587 | 0.9408 | 0.9012 |
| GDP per capita PPP | Jewish Community Size log | 1,603,648 | 0.2875 | 0.0950 |
| GDP per capita PPP | Passport Strength | 1,431,328 | 0.8181 | 0.6257 |
| GDP per capita PPP | Antisemitism Environment Index | 1,604,394 | -0.4981 | -0.3013 |
| GDP Gap ratio | Jewish Community Size log | 1,603,648 | 0.4397 | 0.3563 |
| GDP Gap ratio | Passport Strength | 1,431,328 | 0.6516 | 0.4240 |
| GDP Gap ratio | Antisemitism Environment Index | 1,604,394 | -0.5073 | -0.4283 |
| Jewish Community Size log | Passport Strength | 1,443,997 | 0.0890 | -0.2789 |
| Jewish Community Size log | Antisemitism Environment Index | 1,619,948 | -0.0167 | -0.1011 |
| Passport Strength | Antisemitism Environment Index | 1,445,509 | -0.3508 | -0.1905 |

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
