# Hazard Model Presentation Script

Generated: 2026-06-08

## 1-2 Minute Spoken Explanation

For the survival analysis, I used a Cox proportional hazards model to estimate which characteristics are associated with the timing of departure from Israel. The event is observed departure by the end of 2022, and people who did not depart by then are treated as administratively censored.

I did not treat the first successful Cox model as final. The baseline model was useful because it included the full feature set and had good predictive discrimination, with a C-index of about 0.72. However, the diagnostic tests showed several proportional hazards violations. In simple terms, that means some variables did not have a constant relationship with departure risk over time.

Because this thesis is focused on defensible interpretation, not just prediction, I compared several Cox specifications. I tested the baseline model, a refined model with time interactions and stratification, reduced macroeconomic models, and a service-intensity sensitivity model.

The final recommended model is the refined Cox model. It stratifies by family type and profession bucket, and it allows selected variables, such as age at Aliyah, GDP gap, employability, and unemployment, to vary over follow-up time. This model has a lower C-index than the baseline, but it better addresses the Cox model assumptions, which makes it more appropriate for thesis interpretation.

The main findings were stable. Pre-Aliyah country-context variables remained associated with departure risk, including GDP gap ratio, Jewish community size, passport strength, antisemitism, inflation, and unemployment. Service-use variables were also directionally stable: most service indicators were associated with lower departure risk, especially voucher request, employment promotion, employment center referral, Student Authority, entrepreneurship, income guarantee, advanced Hebrew, and non-voucher courses.

These findings should be interpreted as associations, not causal effects. The model shows which factors are linked to higher or lower departure risk over time, but it does not prove that any factor caused someone to stay or leave.

## Short Backup Version

The baseline Cox model predicted better, but it had more proportional hazards violations. The refined model was selected because it is more defensible for interpretation: it uses stratification and time interactions to handle assumption issues while preserving the main theoretical variables. The core findings were stable across specifications: country-context variables remained important, and most service-use indicators remained associated with lower departure risk.
