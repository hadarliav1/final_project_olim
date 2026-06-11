# Non-Jewish Probability Source Evaluation Memo

## Source Strategy

This feature is derived from the audited Jewish Community Size layer:

`non_jewish_probability = 1 - jewish_share`

The Jewish population numerator and Jewish population share come from the same source framework already used for the Jewish Community Size feature: American Jewish Year Book / DellaPergola World Jewish Population estimates, with 1990 Schmelz and DellaPergola historical estimates for USSR, Soviet republics, Yugoslavia, Czechoslovakia, and Germany-era entities.

For total population, the preferred denominator is the total population implied by the same source's Jews-per-million / share value:

`total_population = jewish_population / jewish_share`

This avoids mixing a Jewish-population estimate from one source year with a World Bank denominator from a different year. World Bank WDI remains the best general-purpose annual population source for modern sovereign states, but it does not solve historical-entity coverage for USSR/Yugoslavia/Czechoslovakia/East-West Germany without successor-state assumptions.

## Source Assessment

| Component | Preferred Source | Strength | Limitation |
|---|---|---|---|
| Jewish population | AJYB / DellaPergola World Jewish Population | Academic demographic estimates; historical reports | Not a fully structured annual country panel |
| Historical Jewish population | Berman Jewish DataBank archived AJYB reports | Source-backed historical entities | Requires report-specific extraction |
| Total population | Same-source implied denominator from pmp/share | Numerator-denominator consistency | Source year may not equal Aliyah year for all rows |
| Alternative total population | World Bank WDI population | Annual modern country panel | Weak historical entity support |

## Methodological Caveat

This feature is mechanically related to Jewish share and conceptually overlaps with Jewish Community Size. It should be assessed critically for redundancy before inclusion.
