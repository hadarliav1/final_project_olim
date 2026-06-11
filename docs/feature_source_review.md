# Feature Source Review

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
