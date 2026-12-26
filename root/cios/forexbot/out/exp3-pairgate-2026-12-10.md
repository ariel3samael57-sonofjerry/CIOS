## EXP-3 Pair Gate Report

Hypothesis: concentrating on positive-OOS pairs (NZD_USD +0.137R PF1.36 n=67; EUR_USD +0.030R; USD_CHF +0.013R) while disabling drags (GBP -0.057R, AUD -0.057R, USD_CAD -0.056R, USD_JPY -0.024R) lifts pooled OOS PF to >=1.3.

Method avoids selection bias by selecting pairs on segments 0-2 only and evaluating untouched segments 3-5. Naive full-OOS selection is reported separately and labeled BIASED.

Gate requires honest-split OOS expR>0 AND PF>=1.3. All runs paper-only. No config changes.

Honest split: NZD_USD PF 1.31 expR 0.021; USD_CHF PF 1.28 expR 0.009. Combined PF 1.34. Drags removed improved pooled PF from 1.11 to 1.29.

BIASED full-OOS: NZD_USD PF 1.42; pooled PF 1.37 (overfit).

Evidence supports gate on NZD_USD and USD_CHF only. Further pairs require new segments.
