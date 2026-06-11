# `all_features_by_id.csv` - column data dictionary

One row per person (`id`). **1,714,999 rows x 43 columns.**
Per-person absorption-service, employability, and Israel-macro features for the olim leaving-Israel model. Built by `scripts/join_all_features.py`.

Notes:
- `*_pct` columns are percentages (e.g. 12.25 = 12.25%).
- Exact-duplicate columns were dropped: `inflation_at_aliyah_year` (= `inflation_pct_at_aliyah`) and `unemployment_at_aliyah_year` (= `unemployment_pct_at_aliyah`).
- `mean_service_typicality` is left blank for non-users; `mean_service_typicality_filled` is the blank-free variant.

## Keys & cohort timing

| column | type | non-null | description |
|---|---|---|---|
| `id` | integer | 100.0% | Person identifier (from data-cleaning-sara/merged_dataset_final_clean.csv). Join key. |
| `aliyah_year` | integer | 100.0% | Year the person made aliyah (immigrated). Source col שנת עליה. |
| `leave_year` | float | 18.8% | Year the person left Israel; blank if they have not left (source שנת עזיבה). |
| `macro_window_end_year` | integer | 100.0% | End of the macro observation window: the leave year if they left within the first 5 years, otherwise min(aliyah_year+4, 2025). Used to compute the window/trend features. |

## Macro conditions in the aliyah year (point-in-time)

| column | type | non-null | description |
|---|---|---|---|
| `inflation_pct_at_aliyah` | float | 100.0% | Israel CPI inflation rate (%) in the aliyah year (2025 manually set to 2.6). |
| `unemployment_pct_at_aliyah` | float | 100.0% | Israel unemployment rate (%) in the aliyah year (1990 backfilled with the 1991-1993 mean). |

## Macro over the first-5-year (or pre-leave) window

| column | type | non-null | description |
|---|---|---|---|
| `avg_inflation_pct_first5yr` | float | 100.0% | Mean Israel inflation rate (%) over aliyah_year..macro_window_end_year inclusive. |
| `avg_unemployment_pct_first5yr` | float | 100.0% | Mean Israel unemployment rate (%) over aliyah_year..macro_window_end_year inclusive. |
| `inflation_pct_at_window_end` | float | 100.0% | Israel inflation rate (%) in macro_window_end_year (the window's closing year). |
| `unemployment_pct_at_window_end` | float | 100.0% | Israel unemployment rate (%) in macro_window_end_year. |
| `inflation_trend_improving` | float | 96.9% | Inflation change over the window: +1 = improved (fell >0.5pp), 0 = roughly flat (\|Δ\|<=0.5pp), -1 = worsened (rose >0.5pp). Blank when the window is a single year. |
| `unemployment_trend_improving` | float | 96.9% | Unemployment change over the window: +1 = improved (fell >0.2pp), 0 = roughly flat (\|Δ\|<=0.2pp), -1 = worsened (rose >0.2pp). Blank when the window is a single year. |

## Employability at aliyah (ILO-weighted)

| column | type | non-null | description |
|---|---|---|---|
| `age_at_aliyah` | integer | 100.0% | Age in years at aliyah (aliyah_year - birth_year). |
| `profession_bucket` | float | 99.8% | Coarse profession group = profession_code // 100 (from קוד מקצוע). Blank if no/unparseable code. |
| `emp_weight_age` | float | 75.3% | ILO employability weight for the person's age bin. |
| `emp_weight_sex` | float | 100.0% | ILO employability weight for the person's sex. |
| `emp_weight_profession` | float | 99.8% | ILO employability weight for the person's profession bucket. |
| `emp_weight_family` | float | 100.0% | ILO employability weight for the person's family type. |
| `implied_employability_score` | float | 75.3% | Implied employability at arrival = emp_weight_age * sex * profession * family * 100. Higher = more employable. Blank when any weight is missing (e.g. minors, unknown profession). |

## Absorption-service usage summary

| column | type | non-null | description |
|---|---|---|---|
| `num_services_used` | integer | 100.0% | Raw count of distinct absorption services the person used (0-10; sum of the 10 service flags). Everyone has a value. |
| `n_services_scored` | integer | 100.0% | Count of the person's used services that could be time-binned and matched the typicality lookup (<= num_services_used; differs only when a service-use was missing its year/life-stage). |
| `mean_service_typicality` | float | 32.5% | Mean service-timing typicality across the person's scored services. BLANK for non-users (unfilled). |
| `mean_service_typicality_filled` | float | 100.0% | Same as mean_service_typicality but non-users/empties filled with the global user-mean (no blanks). |

## Per-service: was the service used? (0/1)

| column | type | non-null | description |
|---|---|---|---|
| `used_voucher_less_courses` | integer | 100.0% | 1 if the person used the courses without vouchers (קורסים ללא ואוצרים) service, else 0. |
| `used_employment_promotion` | integer | 100.0% | 1 if the person used the employment promotion (קידום העסקה) service, else 0. |
| `used_employment_center_referral` | integer | 100.0% | 1 if the person used the employment-center referral (פניה למרכז תעסוקה) service, else 0. |
| `used_voucher_request` | integer | 100.0% | 1 if the person used the voucher request (בקשה לואוצר) service, else 0. |
| `used_supplementary_courses_aid` | integer | 100.0% | 1 if the person used the supplementary courses aid (סיוע משלים לקורסים) service, else 0. |
| `used_income_guarantee` | integer | 100.0% | 1 if the person used the income guarantee (הבטחת הכנסה) service, else 0. |
| `used_artist_aid` | integer | 100.0% | 1 if the person used the artist aid (סיוע לאומן) service, else 0. |
| `used_advanced_hebrew` | integer | 100.0% | 1 if the person used the advanced Hebrew (עברית מתקדמת) service, else 0. |
| `used_entrepreneurship_request` | integer | 100.0% | 1 if the person used the entrepreneurship request (קיום בקשה ליזמות) service, else 0. |
| `used_student_authority` | integer | 100.0% | 1 if the person used the student authority (מנהל הסטודנטים) service, else 0. |

## Per-service: service-timing typicality

| column | type | non-null | description |
|---|---|---|---|
| `typicality_voucher_less_courses` | float | 100.0% | Service-timing typicality of courses without vouchers (קורסים ללא ואוצרים): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_employment_promotion` | float | 100.0% | Service-timing typicality of employment promotion (קידום העסקה): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_employment_center_referral` | float | 100.0% | Service-timing typicality of employment-center referral (פניה למרכז תעסוקה): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_voucher_request` | float | 100.0% | Service-timing typicality of voucher request (בקשה לואוצר): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_supplementary_courses_aid` | float | 100.0% | Service-timing typicality of supplementary courses aid (סיוע משלים לקורסים): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_income_guarantee` | float | 100.0% | Service-timing typicality of income guarantee (הבטחת הכנסה): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_artist_aid` | float | 100.0% | Service-timing typicality of artist aid (סיוע לאומן): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_advanced_hebrew` | float | 100.0% | Service-timing typicality of advanced Hebrew (עברית מתקדמת): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_entrepreneurship_request` | float | 100.0% | Service-timing typicality of entrepreneurship request (קיום בקשה ליזמות): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
| `typicality_student_authority` | float | 100.0% | Service-timing typicality of student authority (מנהל הסטודנטים): P(this service \| age-band x years-since-aliyah x family x sex x prior-use), i.e. how typical its timing was for the person's life-stage. Unused/un-timeable cells are filled with this service's mean typicality among its users (not 0/blank). |
