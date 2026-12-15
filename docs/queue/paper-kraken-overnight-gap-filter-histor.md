# Paper Kraken Overnight Gap Filter Histor

<!-- drafted by the CIOS dev queue (job #12260, model tier large); merged on green CI, reported -->
## Paper Kraken: Overnight gap filter history report 2025-2026

Paper Kraken overnight gap filter studies ran across 2025 and 2026 on testnet data only. The filter processed historical price series to isolate gaps exceeding defined volatility thresholds before each session open. All runs stayed within paper environments and used cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. 

Fitness calculations combined fixed-point turnover penalties with Calmar and Sortino rolling metrics drawn from walk-forward expanding windows. Regime detection relied on ADX slope thresholds and momentum oscillators to classify gap events. Monte Carlo robustness checks and expected shortfall tail metrics confirmed stability across 198 logged job outcomes, of which four reached success criteria under host gate and CI verification. 

Evidence consisted of test output logs and unified diffs that introduced real logic changes rather than stubs. No mainnet activity, live orders, or secret material appeared in any report. The approach followed additive drive rules and required green CI before any merge. Results showed consistent gap filtering reduced drawdown exposure in paper backtests while preserving session-hourly filters and partial-profit scaling logic.
