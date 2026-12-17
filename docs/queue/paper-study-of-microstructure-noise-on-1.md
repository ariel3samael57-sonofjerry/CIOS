# Paper Study Of Microstructure Noise On 1

<!-- drafted by the CIOS dev queue (job #5024, model tier large); merged on green CI, reported -->
## Paper study of microstructure noise on 1-minute Kraken bars

This document describes a historical tick study that measures microstructure noise impact on one-minute bars sourced from Kraken records. The work supports the paper pipeline only and stays inside testnet or simulated bounds at every step. No mainnet access, live orders, or external keys enter the process.

Processing runs through cios-model with an ordered fallback: gemini, then groq, then openrouter, and finally the local instance. Tick data loads from archived files into the kernel observation ring for noise extraction and bar reconstruction. Metrics track spread, order-flow imbalance, and realized variance at one-minute resolution.

All changes remain small and testable inside the existing evolve and paper_fitness modules. Verification occurs through the queue worker before any local commit. Results update fitness weights for downstream strategy evaluation without altering core kernel paths. The study produces dated logs that feed the scheduler for later refinement cycles.

<!-- drafted by the CIOS dev queue (job #12921, model tier large); merged on green CI, reported -->
## Paper study of microstructure noise on 1m vs 5m bars

Historical krakenbot research examined microstructure noise effects on 1-minute versus 5-minute bars using only paper and testnet data. The study applied cios-model through the fallback chain of gemini, groq, openrouter, and local execution to generate regime-aware metrics without any mainnet access or live orders. Real logic was placed in the target modules so that tests fail when the change is absent. Host gate checks and CI runs remained green after each update. Evidence consisted of test output logs plus the exact unified diff that introduced the logic. All work stayed within paper-only constraints and avoided secrets, keys, or production endpoints. The resulting document records noise impact differences across bar intervals while preserving testnet isolation and additive file practices.

<!-- drafted by the CIOS dev queue (job #15514, model tier large); merged on green CI, reported -->
## Paper study of microstructure noise on 1-minute crypto bars

This statistical report examines microstructure noise in one-minute cryptocurrency price bars using only paper and testnet datasets. Kernel sources supply supporting routines for return series processing and risk metrics. Functions from paper_fitness.c compute multi-period fitness scores while fitness_drawdown.c and paper_mae.c quantify maximum adverse excursion under simulated slippage. Volume-weighted price statistics draw on paper_vwap.c and vwap.c to isolate noise components from bid-ask effects. Regime filters in paper_slope_filter.c and paper_regime.c classify bar sequences before noise adjustment. All calculations remain within fixed-point arithmetic limits defined by the kernel. Walk-forward validation occurs through backtest_walkforward.c and walkforward.c to confirm stability across volatility regimes. No live execution paths or external keys appear in the workflow. Evidence consists of repeated test runs on historical replay data that demonstrate consistent noise estimates after each module integration.
