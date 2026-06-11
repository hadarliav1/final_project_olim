# Happiness Feature Feasibility Assessment

## Expected Coverage Before Production Build

Coverage is calculated conservatively using the latest observed happiness score for the origin country **no later than the immigrant's Aliyah year**. This avoids future leakage.

- Total immigrant rows: 1,628,784
- Expected covered rows: 369,501
- Expected missing rows: 1,259,283
- Expected coverage: 22.69%
- Public panel years used in assessment: 2011-2025
- Rows before 2011: 1,259,015 (77.3%)
- Historical-country rows: 564,294
- Historical-country missing rows: 564,287

## Historical Country Feasibility

The public happiness panel does not provide direct historical entities for USSR, Yugoslavia, Czechoslovakia, East Germany, or West Germany. These should not be automatically mapped to successor states because life satisfaction surveys are country-institution specific and post-dissolution scores would introduce future leakage and conceptual mismatch.

## Practical Implication

Expected coverage is far below 90%. The main reason is not a country-code mapping bug; it is temporal incompatibility. Most of this immigration dataset begins before the available public happiness panel. A production feature would either have very low valid pre-Aliyah coverage or require post-Aliyah approximations, which would be methodologically weak.
