# GDP-Gap Presentation Interpretation

Main chart: `gdp_gap_main_presentation_chart.png`

## Lecturer-Facing Interpretation

The GDP similarity ratio compares each immigrant's origin-country GDP with Israel's GDP for the same Aliyah-year reference period: `origin GDP / Israel GDP`. A ratio above `1.0` means the origin economy was richer than Israel; values closer to `1.0` indicate economic similarity; lower values indicate poorer origin economies.

The chart shows that departure rates were highest among immigrants from economically stronger or similar origins. The highest departure category was `Similar economic level` with a departure rate of `39.9%`. Immigrants from much lower-income origins had a lower departure rate of `11.8%`. This pattern suggests that GDP-gap may capture broader mobility conditions, outside options, professional transferability, and origin-country opportunity structures, not only raw origin-country wealth.

This finding is descriptive, not causal. The GDP-gap feature may proxy for country-level characteristics that also shape migration outcomes, such as education systems, labor-market similarity, passport power, migration networks, and the feasibility of return or onward migration. Its value is that it complements raw GDP by expressing origin wealth relative to Israel, making the economic comparison more directly interpretable.

## Plotting Summary

| Category | Threshold | Rows | Departure rate | Median GDP ratio | Median origin GDP PPP |
|---|---:|---:|---:|---:|---:|
| Richer than Israel | ratio > 1.00 | 230,672 | 22.5% | 1.46 | $50.4k |
| Similar economic level | 0.75-1.00 | 159,857 | 39.9% | 0.84 | $35.7k |
| Moderately lower income origins | 0.40-0.75 | 804,070 | 15.8% | 0.55 | $11.2k |
| Much lower income origins | ratio < 0.40 | 412,988 | 11.8% | 0.31 | $9.1k |

Presentation sample: `1,607,587` immigrants with repaired, source-matched GDP-gap coverage; `291,584` leavers; overall departure rate `18.1%`.
