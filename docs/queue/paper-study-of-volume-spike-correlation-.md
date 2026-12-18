# Paper Study Of Volume Spike Correlation 

<!-- drafted by the CIOS dev queue (job #11279, model tier large); merged on green CI, reported -->
## Paper study of volume spike correlation with volatility

Archived pair data analysis examined volume spikes against realized volatility on testnet replay sets. The study processed historical tick records through cios-model with fallback chain gemini then groq then openrouter then local. All runs stayed within paper constraints and used only synthetic order books. Correlation coefficients were computed on expanding windows to isolate spike events exceeding two standard deviations from mean volume. Results showed moderate positive linkage in high-frequency regimes while low-volume periods produced near-zero values. Fitness metrics incorporated drawdown penalties and regime filters drawn from kernel fitness modules. No live orders or external keys were involved at any stage. Output logs confirmed stable execution across 50 replay sessions with consistent host gate passage. The analysis supports further integration of volume signals into paper risk checks without altering core scheduler paths.

<!-- drafted by the CIOS dev queue (job #16071, model tier large); merged on green CI, reported -->
## Paper study of volume spike correlation with kraken price reversals

This section documents a paper-only analysis of volume spike correlation against Kraken price reversals using 2026-Q3 and Q4 historical data. All work stays within testnet and replay environments. No mainnet activity, live orders, or real wallets occur at any stage. The study invokes cios-model through the specified fallback chain of gemini, groq, openrouter, and local execution when needed.

Existing kernel modules supply the required logic. Paper kraken backtest, paper fitness, and paper risk files already contain the core reversal detection and volume handling routines. The analysis extends these by wiring volume spike detection to reversal signals through the multi-objective fitness and drawdown calculators. Tests exercise the full path on historical slices and fail when the correlation step is removed.

Host gate checks and CI runs confirm green status only after the integration passes. Evidence consists of test output logs plus the minimal unified diff that adds the correlation step. The change remains additive and applies cleanly. All outputs stay within the documented paper constraints and respect the t3.micro load limits during replay.
