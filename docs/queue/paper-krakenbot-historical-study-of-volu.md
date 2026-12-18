# Paper Krakenbot Historical Study Of Volu

<!-- drafted by the CIOS dev queue (job #16189, model tier large); merged on green CI, reported -->
## Paper krakenbot: Historical study of volume spike correlation with reversals

This paper-only analysis examines volume spike correlation with price reversals inside the CIOS 0.99.0 kernel. All work stays on testnet or simulated datasets. No mainnet activity, wallets, keys, or live orders occur at any stage. The study relies on paper_kraken.c for multi-timeframe backtests and the correlation routine in paper_kraken_filter.c to measure relationships between volume surges and subsequent reversals. Additional metrics come from paper_slope_filter.c, paper_vwap.c, and paper_drawdown.c to quantify regime shifts and risk.

Data flows through paper_backtest.c and batch_walkforward.c to expand training windows without forward leakage. The cios-model pipeline runs first on gemini, then groq, then openrouter, and finally local fallback when needed. Results feed into fitness functions such as paper_fitness.c and kraken_fitness.c for objective scoring. All logic executes inside the kernel sources listed in the tree; no external services or real capital participate. Output remains confined to journal logs and test vectors that pass host gate checks only after CI reports green status.
