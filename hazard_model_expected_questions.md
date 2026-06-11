# Hazard Model Expected Committee Questions

Generated: 2026-06-08

## 1. Why did you test more than one Cox model?

Because the first successful model is not automatically the best thesis model. I tested multiple specifications to check whether the findings were robust and whether the Cox proportional hazards assumption was reasonable. The goal was not only prediction, but defensible interpretation.

## 2. Why was the baseline model not selected?

The baseline model had the highest C-index, but it also had 14 proportional hazards diagnostic flags. That means several variables did not have stable associations with departure risk over time. I kept the baseline as a sensitivity benchmark, but I did not treat it as the final inferential model.

## 3. Why did the C-index decrease in the refined model?

The refined model was not optimized only for prediction. It was adjusted to address proportional hazards issues through stratification and time interactions. Those changes made the model more assumption-aware, but they reduced predictive discrimination. A lower C-index does not automatically mean a worse thesis model if the goal is interpretation rather than pure prediction.

## 4. Why select a model with a lower C-index?

Because the thesis question is about interpretable associations with departure risk. The baseline model ranked individuals better, but the refined model handled the model assumptions more carefully. For thesis defense, a model with slightly weaker prediction but better diagnostic validity can be more appropriate.

## 5. What is a proportional hazards violation?

The Cox model assumes that a variable's association with the hazard is proportional over time. If this assumption is violated, the effect of that variable changes during follow-up. For example, a factor might be strongly associated with departure risk early after Aliyah but less strongly later.

## 6. How did you address proportional hazards violations?

For categorical variables, I used stratification where appropriate. For continuous variables, I added interactions with log follow-up time. This allowed selected associations to vary over time instead of forcing one constant hazard ratio.

## 7. Why not just remove variables that violated the assumption?

Because some of those variables are theoretically important. Removing variables only because they are statistically inconvenient can weaken the thesis. Instead, I adjusted the model structure so those variables could remain while being interpreted more carefully.

## 8. Why stratify by family type and profession bucket?

Those are categorical variables where the baseline hazard may plausibly differ across groups. Stratification allows each group to have its own baseline hazard pattern, while still estimating the effects of the other covariates.

## 9. What do the time-interaction terms mean?

They mean the association between that variable and departure risk changes over follow-up time. For example, the GDP gap ratio has both a main effect and a log-time interaction, so its association is not summarized by one constant hazard ratio across all years.

## 10. Are the service-use variables still important after refinement?

Yes. The service-use findings were directionally stable. In the refined model, 9 of 10 individual service indicators had hazard ratios below 1. The strongest lower-risk associations included voucher request, employment promotion, employment center referral, Student Authority, entrepreneurship, income guarantee, advanced Hebrew, and non-voucher courses.

## 11. Does that mean services caused immigrants to stay?

No. The model estimates associations, not causal effects. Service use may reflect support, but it may also reflect selection into services, eligibility rules, administrative processes, or unobserved immigrant needs.

## 12. Why are the results not causal?

This is observational administrative data. Immigrants were not randomly assigned to services or country-context conditions. Even with many controls, unobserved differences may remain. Therefore, the correct wording is "associated with higher or lower departure risk," not "caused departure" or "prevented departure."

## 13. Which findings are most robust?

The most robust findings are that pre-Aliyah country-context variables remain relevant and that service-use variables are broadly associated with lower departure risk. The diagnostics showed that service variables were directionally stable 10 of 10, and pre-Aliyah context variables were directionally stable 7 of 7.

## 14. Which variables require the most caution?

Variables with time interactions require caution because their associations change over follow-up time. These include age at Aliyah, GDP gap ratio, implied employability score, and unemployment at Aliyah. Antisemitism also remained flagged in the refined PH diagnostics.

## 15. What should be shown in the thesis presentation?

I would show the model comparison table, the refined model forest plot, and one slide explaining the tradeoff: the baseline model predicts better, but the refined model is more defensible for interpretation because it responds to the proportional hazards diagnostics.
