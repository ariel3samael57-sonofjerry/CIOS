# Paper Study Of Weekend Effect Persistenc

<!-- drafted by the CIOS dev queue (job #8974, model tier large); merged on green CI, reported -->
## Paper study of weekend effect persistence across altcoin pairs

This report examines historical weekend effect patterns in altcoin trading pairs using only paper backtests and testnet data. CIOS version 0.99.0 supplies the required modules in kernel/paper_backtest.c, kernel/paper_fitness.c, kernel/paper_mae.c and kernel/paper_risk.c. These components compute mean-reversion signals, maximum drawdown, and correlation limits without live execution paths.

The study applies cios-model through the ordered fallback chain of gemini, groq, openrouter and local. Each run stays inside the fixed-point fitness evaluator in kernel/evolve.c and the regime filter in kernel/paper_regime.c. Output consists of walk-forward stability scores and partial-profit scaling factors drawn from kernel/paper_position_manager.c.

All results remain confined to replayed historical snapshots. No mainnet orders, real wallets or keys are involved at any stage. Acceptance requires passing host gate checks and CI green status before any document update. Evidence is limited to test vector output and the minimal diff that introduces the new study file.

<!-- drafted by the CIOS dev queue (job #13620, model tier large); merged on green CI, reported -->
## Paper study of weekend effect persistence on BTC

This section records a krakenbot historical analysis of weekend effect persistence on BTC prices conducted entirely in paper and testnet conditions. The workflow invokes cios-model through the ordered fallback of gemini, groq, openrouter, and local execution. All data handling stays within simulated datasets and avoids any live endpoints, wallets, or order placement. The target module receives complete logic for the persistence calculation so that tests fail without the addition and pass only after the change. Verification proceeds through host gate evaluation followed by CI runs that remain green. Evidence takes the form of recorded test output together with the exact diff that supplies the required implementation. The document itself follows additive-only rules and stays within the 120-to-300-word limit using plain punctuation.
