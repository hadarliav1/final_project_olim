# Democracy / Freedom Source Evaluation

## Recommendation

Primary source: **V-Dem Electoral Democracy Index**.

Primary feature: **Electoral Democracy Index**, scaled 0-1.

Secondary measure retained in the feature table: **Liberal Democracy Index**, also from V-Dem, for optional robustness/context.

## Implemented Panel

- Extract used: Our World in Data Grapher export of V-Dem electoral and liberal democracy indices.
- Available years in the extract: 1789-2025.
- Required project window: 1990-2022.
- Unit of observation: country/entity-year.
- Assignment rule: exact origin-country code + Aliyah year only.
- Modern snapshot proxies used: none.
- Statistical imputation used: none.
- Historical entities exposed directly in the public extract include East Germany and West Germany, but the immigrant rows for those entities did not align to available entity-years. USSR, Yugoslavia, and Czechoslovakia are not exposed as direct entities in this public OWID extract and were intentionally left missing rather than mapped to successor states.

## Source Comparison

| Source | Coverage | Historical-country support | Methodology | Reproducibility | Assessment |
|---|---|---|---|---|---|
| V-Dem | Country-year, long historical coverage; public data through 2025 in the OWID extract used here | Some historical entities present, including East/West Germany; USSR/Yugoslavia/Czechoslovakia not exposed as direct entities in the public OWID file | Expert-coded and measurement-model democracy indices | Public and reproducible | Best source |
| Freedom House | Since 1972; 195 countries and 13 territories in current report | Good modern country coverage; historical Excel archives exist | Political rights and civil liberties | Data access is public for academic use but less convenient for automated pipeline | Strong alternative, less ideal than V-Dem for this build |
| Polity IV/Polity5 | 1800-2018 major independent states | State-centered, not all territories; ends before 2022 | Authority characteristics / regime score | Public | Useful historical comparison, insufficient 2019-2022 coverage |
| Economist Democracy Index | Modern annual index, starts 2006 | Weak historical depth | Expert/index scoring | Not as open/historical | Not suitable for 1990-2022 historical feature |
| World Governance Indicators | 1996 onward, governance dimensions | Not a democracy index; modern states only | Governance perception/estimates | Public | Comparison only, not primary |

Source links:

- V-Dem dataset: https://www.v-dem.net/data/the-v-dem-dataset/
- OWID electoral democracy index CSV: https://ourworldindata.org/grapher/electoral-democracy-index
- Freedom House Freedom in the World: https://freedomhouse.org/report/freedom-world
- Polity Project: https://www.systemicpeace.org/polityproject.html
- Worldwide Governance Indicators: https://www.worldbank.org/en/publication/worldwide-governance-indicators

## Feature Definition

The primary measure is the V-Dem Electoral Democracy Index because it directly captures electoral competition, suffrage, clean elections, elected officials, and freedoms of association/expression around elections. It is more interpretable for the migration question than the full liberal democracy index, and it is more historically stable and open than the Economist index.
