# Paper Study Of Btc Volume Profile Patter

<!-- drafted by the CIOS dev queue (job #13319, model tier large); merged on green CI, reported -->
## Paper study of BTC volume profile patterns 2025-2026

Historical analysis of BTC volume profile patterns from 2025-2026 relies on the paper krakenbot components within the CIOS kernel. These modules support backtesting and fitness evaluation on historical datasets only. Files such as paper_kraken_backtest.c, paper_backtest.c, and paper_fitness.c provide the core logic for session filtering, rolling beta stability checks, and drawdown measurement. Additional support comes from walkforward.c, monte_carlo.c, and fitness_drawdown.c to run expanding window tests and robustness checks without any live execution.

The study applies regime detection from paper_regime.c and slippage models from paper_slippage.c to volume profile data. All runs stay inside testnet or paper environments using the documented fallback chain of cios-model instances. No mainnet access, real wallets, or order placement occurs at any stage. Test vectors confirm that changes to these modules produce measurable differences in output metrics such as profit factor and maximum drawdown. Host gate verification plus CI results supply the required evidence of correct integration. The resulting document records only these controlled historical outcomes.
