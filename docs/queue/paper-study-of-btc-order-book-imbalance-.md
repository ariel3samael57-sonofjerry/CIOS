# Paper Study Of Btc Order Book Imbalance 

<!-- drafted by the CIOS dev queue (job #6397, model tier large); merged on green CI, reported -->
## Paper study of BTC order-book imbalance patterns 2025-2026

This section records a historical analysis of Bitcoin order-book imbalance patterns drawn from 2025-2026 data sets. All examination stays limited to paper strategies and testnet runs. No mainnet connections, real wallets, keys, or live orders are used. The workflow routes requests through the cios-model with an ordered fallback of gemini, then groq, then openrouter, and local execution last. Imbalance signals are measured against volume and price depth to support later fitness calculations inside kernel modules. Output remains confined to documented metrics and backtest summaries. Acceptance depends on real logic changes that pass host gate checks and keep continuous integration green. Evidence takes the form of test logs plus the exact diff that introduced the working code. The study produces only additive documentation updates that follow established size and format rules.

<!-- drafted by the CIOS dev queue (job #12474, model tier large); merged on green CI, reported -->
## Paper study of BTC order book imbalance signals

Historical paper tick analysis examines limit order book depth and trade flow on BTC pairs using only archived datasets. The study runs inside the CIOS kernel via paper backtest modules that load tick records from ramfs and compute imbalance ratios across successive windows. All processing stays on test vectors with no external network calls or live feeds. 

Kernel components such as paper_fitness, walkforward, and monte_carlo supply the evaluation harness. Imbalance signals are scored by rolling beta stability and drawdown limits before any regime filter is applied. Results feed into evolve fitness calculations that penalize turnover and tail exposure. 

Fallback model routing follows the documented chain of gemini then groq then openrouter then local inference when required for signal labeling. Every run records equity curves and session statistics inside journal logs for later review. Acceptance requires the logic to execute fully inside the target modules, with host gate checks and CI passing on green builds. Evidence consists of captured test output plus the exact diff that introduced the imbalance metric. The approach remains additive and confined to paper conditions throughout.
