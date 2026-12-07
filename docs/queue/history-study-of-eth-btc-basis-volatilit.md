# History Study Of Eth Btc Basis Volatilit

<!-- drafted by the CIOS dev queue (job #3315, model tier large); merged on green CI, reported -->
## History study of ETH/BTC basis volatility 2025-2026

Paper analysis of public tick data examines ETH/BTC basis volatility across 2025-2026. The study processes historical records through cios-model with fallback chain gemini then groq then openrouter then local. All work remains on paper or testnet. No mainnet activity occurs and no real wallets or keys are involved.

Data ingestion draws from public sources into kernel components such as paper_backtest and monte_carlo modules. Volatility metrics track basis spreads between spot and futures positions. Statistical summaries include mean reversion signals and correlation limits drawn from paper_risk routines. Results feed into fitness_calmar and paper_fitness structures for robustness checks.

The analysis records outcomes in journal and observe modules. Scheduler priorities favor test_vectors and milestone entries when evaluating model paths. Output stays within documented word limits and uses plain punctuation. Mid remote model selection applies when prior local attempts produce incomplete records. All steps respect additive drive rules and green CI checks before any merge.
