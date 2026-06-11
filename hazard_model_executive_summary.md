# Hazard Model Executive Summary

Generated: 2026-06-08

- Multiple Cox specifications were tested because the first baseline model had strong prediction but 14 proportional hazards diagnostic flags; the final model needed to support defensible interpretation, not only prediction.

- The refined Cox model was selected because it addressed assumption issues using stratification by `family_type` and `profession_bucket` plus log-time interactions for key continuous variables.

- The refined model has a lower C-index than the baseline (`0.6329` vs. `0.7175`), but it is more appropriate for thesis inference because it better handles non-proportional hazards.

- The main findings were robust: pre-Aliyah context variables remained relevant, and service-use indicators were broadly associated with lower departure risk.

- All conclusions should be presented as associations with higher or lower departure risk, not as causal effects.
