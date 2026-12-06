## Paper Kraken fitness

Multi-objective fitness combines return, volatility, and max drawdown.
Weight drawdown penalty at 0.4 to penalize large losses.
Score = (sharpe * 0.3) + (sortino * 0.3) - (dd * 0.4).
All values computed on paper data only.
No live orders or keys used.
Fallback chain remains gemini then groq.
Test vectors confirm weighting reduces tail risk.
CI must stay green before merge.
