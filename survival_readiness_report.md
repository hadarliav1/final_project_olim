# Survival Readiness Report

Generated: 2026-06-06T13:03:42

Dataset inspected: `master_analysis_dataset_1990_2022_model_ready.csv`

No hazard model was run.

## Survival Fields

- Event variable: `left_israel_original`
- Censoring indicator: `left_israel_original == 0`
- Observed leave year: `leave_year`
- Time origin: `aliyah_year`
- Survival time variable: not stored explicitly; derive as `leave_year - aliyah_year` for events and `2022 - aliyah_year` for censored observations.

## Validation

| Check | Value |
| --- | ---: |
| Event values observed | `[0, 1]` |
| Invalid event values | 0 |
| Missing event values | 0 |
| Event rows with missing leave year | 0 |
| Non-event rows with non-missing leave year | 0 |
| Negative event survival times | 0 |
| Zero-year event durations | 28,357 |
| Impossible leave years (`leave_year < aliyah_year`) | 0 |
| Event leave years after 2022 requiring follow-up-horizon decision | 76,252 |
| Negative censored durations using 2022 censoring | 0 |
| Upstream unique immigrant IDs | 1,628,784 |
| Upstream duplicate immigrant IDs | 0 |

## Readiness Conclusion

Structurally survival-valid: `True`

Ready for hazard modeling without additional follow-up-horizon decision: `False`

## Recommendation

Before hazard modeling, create an explicit modeling field such as `survival_duration_years` and decide the follow-up horizon. If the thesis follow-up is administratively censored at 2022, departures in 2023-2025 should be recoded as censored at 2022. If observed follow-up is allowed through 2025, derive event durations using the observed `leave_year`.
