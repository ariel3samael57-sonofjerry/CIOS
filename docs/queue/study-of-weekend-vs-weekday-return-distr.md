# Study Of Weekend Vs Weekday Return Distr

<!-- drafted by the CIOS dev queue (job #5389, model tier large); merged on green CI, reported -->
## Study of weekend vs weekday return distributions

This paper-only historical analysis examines return distributions for selected asset pairs across weekend and weekday periods. The study draws from archived price series processed through the CIOS kernel paper backtest modules. All computations remain confined to test vectors and synthetic regimes with no live execution paths.

Analysis proceeds via cios-model invoked through the fallback chain of gemini, groq, openrouter, and local. Each run records mean, variance, skewness, and tail metrics separately for Friday close to Sunday open versus standard trading days. Results feed into existing fitness and risk-budget functions to quantify any systematic weekend effect.

Output consists of tabulated distribution statistics and regime labels only. No orders, keys, or external accounts are referenced. The workflow requires host-gate verification and test passage before any further refinement.
