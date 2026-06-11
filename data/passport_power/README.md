# Passport Power Source

File: `henley_rank_by_year_2006_2025.csv`

This file is the source-backed replacement for the older hard-coded
`passport_power` anchors.

Source:
- TidyTuesday 2025-09-09 Henley Passport Index dataset
- Raw CSV: `https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2025/2025-09-09/rank_by_year.csv`
- TidyTuesday repository: `https://github.com/rfordatascience/tidytuesday/tree/main/data/2025/2025-09-09`

Provenance stated by the TidyTuesday article:
- Data is sourced from the Henley Passport Index API / Henley & Partners.
- Passport score is the number of destinations accessible visa-free, via visa
  on arrival, visitor permit, or ETA without pre-departure approval.

Coverage:
- 2006-2025.

Research policy:
- Values before 2006 are not imputed in the gold dataset.
- Pre-2006 `passport_power` is missing by design.
- Any passport-power analysis is therefore a 2006-2025 source-backed analysis.
