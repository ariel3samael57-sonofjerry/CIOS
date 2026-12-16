# Paper Backtest Latency Distribution Repo

<!-- drafted by the CIOS dev queue (job #14741, model tier large); merged on green CI, reported -->
## Paper backtest latency distribution report

Paper backtest latency distribution report covers execution timing measurements for paper-only workloads in CIOS version 0.99.0. The study draws from kernel sources including paper_backtest.c, backtest_walkforward.c, batch_walkforward.c, paper_fitness.c, paper_risk.c, and walkforward.c. All runs remain restricted to testnet or simulated environments with no mainnet access, real wallets, keys, or live orders permitted.

Timing data collection focuses on functions such as walk_forward_expanding, batch_walkforward, paper_fitness, and related regime filters. Measurements record distribution across repeated sessions to identify variance in paper execution paths. Fallback model chain uses cios-model first with gemini, then groq, then openrouter, then local inference only when prior options are unavailable.

Evidence consists of test output logs and unified diffs that introduce real logic changes. Tests must fail without the modification and pass after application. Host gate checks and CI status remain green before any merge. The report stays within 120 to 300 words using plain ASCII text and factual statements only.
