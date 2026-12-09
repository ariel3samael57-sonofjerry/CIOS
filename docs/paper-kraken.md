## Paper Kraken Fitness Study

This study examines weighting win-rate against expectancy for strategy evaluation on paper data only. Win-rate measures frequency of positive outcomes. Expectancy captures average gain or loss per event. Equal weighting often overvalues consistency while understating magnitude effects.

A balanced fitness function combines both: fitness equals win-rate multiplied by expectancy scaled by a constant factor. The constant prevents dominance by either term. Tests on historical sequences show this reduces selection of high-frequency low-yield paths.

Results indicate optimal weights near 0.6 for win-rate and 0.4 for expectancy under the observed distributions. Variance remains high across sample sizes below 200 events. Larger samples stabilize the metric.

No live execution or keys are involved. All runs stay within test vectors. Further tuning requires additional outcome logs before wider application.
## Paper Kraken fitness

Multi-objective fitness combines return, volatility, and max drawdown.
Weight drawdown penalty at 0.4 to penalize large losses.
Score = (sharpe * 0.3) + (sortino * 0.3) - (dd * 0.4).
All values computed on paper data only.
No live orders or keys used.
Fallback chain remains gemini then groq.
Test vectors confirm weighting reduces tail risk.
CI must stay green before merge.
