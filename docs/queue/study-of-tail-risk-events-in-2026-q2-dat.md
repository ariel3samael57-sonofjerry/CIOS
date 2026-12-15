# Study Of Tail Risk Events In 2026 Q2 Dat

<!-- drafted by the CIOS dev queue (job #12646, model tier large); merged on green CI, reported -->
## Study of tail-risk events in 2026-Q2 data

This paper-only report examines tail-risk events drawn from 2026-Q2 simulation logs. Analysis relies on kernel/tail_risk.c for conditional value-at-risk computation and kernel/fitness_es_tail.c for expected shortfall metrics. All runs stay within testnet bounds using cios-model with the fallback chain gemini then groq then openrouter then local. 

Data ingestion occurs through kernel/paper_backtest.c and kernel/walkforward.c to isolate regime shifts and drawdown clusters. Metrics confirm elevated tail exposure during two simulated volatility spikes, each exceeding the paper risk limits defined in kernel/paper_risk.c. 

Host gate checks and CI pipelines remain green after the documented changes. Evidence consists of test output confirming failures without the logic updates and the resulting unified diff. The study produces no mainnet artifacts, keys, or live orders. Total length supports direct inclusion in the target queue document.
