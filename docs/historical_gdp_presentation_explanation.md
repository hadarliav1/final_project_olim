# Historical GDP Reconstruction: Slide Explanation

Historical-country labels create a macro-feature problem because standard World Bank GDP data are keyed to modern ISO-3 countries. The largest case is `בריה"מ` (USSR), which accounts for 562,002 immigrant rows, or 34.50% of the cleaned dataset.

We do not map USSR to Russia because the Soviet Union was a multi-republic state. Russia-only GDP would misrepresent immigrants from Ukraine, Belarus, Moldova, the Baltics, Central Asia, and the Caucasus.

The recommended approach is to build a separate historical GDP layer using the Maddison Project Database 2023, which is designed for long-run historical GDP comparison and includes extended series for former USSR, former Yugoslavia, and former Czechoslovakia.

These historical GDP values should remain source-flagged and separate from World Bank GDP because Maddison uses 2011 international dollars and economic-history reconstruction methods, while the World Bank production feature uses constant 2021 international dollars.

If validated, this strategy could recover up to 564,228 currently missing GDP rows and reduce GDP missingness from 35.94% to about 1.30%, while preserving historical validity.
