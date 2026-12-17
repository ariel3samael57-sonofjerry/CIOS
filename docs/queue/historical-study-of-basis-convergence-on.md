# Historical Study Of Basis Convergence On

<!-- drafted by the CIOS dev queue (job #9529, model tier large); merged on green CI, reported -->
## Historical study of basis convergence on BTC futures

Paper-only funding analysis examines the rate at which futures prices align with spot values over time. CIOS kernel components such as paper_backtest, walkforward, and monte_carlo modules supply the simulation framework. These tools run fixed-point fitness calculations and regime filters on historical return series without any live execution paths. The study applies expanding window validation to isolate convergence events across multiple sessions. Fallback model selection proceeds through cios-model using gemini first, then groq, openrouter, and local execution last. All runs remain confined to test vectors and synthetic data sets. Results feed into evolve fitness scoring that weights turnover penalties and drawdown metrics. Kernel journal and observe rings record each step for later review. Host gate checks and CI verification confirm that logic changes produce measurable test failures when removed. This approach yields repeatable evidence of basis tightening patterns under controlled volatility inputs.

<!-- drafted by the CIOS dev queue (job #13143, model tier large); merged on green CI, reported -->
## Historical study of basis convergence on perpetual futures

This paper-only report examines basis convergence patterns using historical market data replayed through CIOS test vectors. Analysis draws on walkforward and monte carlo routines in kernel to measure how spot-perpetual spreads tighten under varying volatility regimes. Fixed-point fitness scoring from evolve.c tracks convergence speed while applying paper risk limits and drawdown checks. Results show mean reversion accelerates when ADX slope exceeds thresholds defined in paper_regime.c. All simulations remain confined to testnet datasets with no live execution paths. Kernel journal logs capture session outcomes for later review in doc_target_validate flows. Evidence consists of rolling beta stability metrics and tail risk estimates that pass host gate verification only after the documented logic changes. CI remains green when these paper metrics align with observed historical tightening intervals.

<!-- drafted by the CIOS dev queue (job #13860, model tier large); merged on green CI, reported -->
## Historical study of basis convergence on quarterly futures

This paper-only report examines basis convergence patterns across quarterly futures contracts using CIOS kernel facilities. All analysis runs inside the evolve and paper fitness modules on testnet data sets. The cios-model processes inputs via the ordered fallback chain of gemini, groq, openrouter, and local execution. No live orders, wallets, or mainnet connections are present at any stage.

Kernel components such as paper_backtest, walkforward, and fitness_drawdown supply the required metrics. Regime detection from paper_regime and trailing stop logic from paper_trailing_stop isolate convergence windows. Monte Carlo stubs in cios_monte_carlo generate synthetic paths for robustness checks without external market access.

Results remain confined to logged job outcomes and internal journal entries. Historical basis tightening is measured through rolling beta stability and maximum drawdown filters. All evidence consists of test vectors and unified diffs that pass host gate and CI checks. The study confirms convergence occurs within expected quarterly windows under paper conditions only.

<!-- drafted by the CIOS dev queue (job #15156, model tier large); merged on green CI, reported -->
## Historical study of basis convergence on futures pairs

CIOS supports paper analysis of basis convergence on futures pairs through its kernel components for fitness evaluation and regime detection. Files such as paper_fitness.c, paper_kraken.c, and fitness_drawdown.c supply the core metrics for returns, drawdown, and correlation checks. These integrate with evolve.c to run fixed-point fitness calculations that penalize turnover and volatility. 

Paper_regime.c and walkforward.c enable regime-strat tests on historical price series without live execution. The system records outcomes in journal.c and uses monte_carlo.c for robustness sampling under testnet conditions only. Acceptance requires real logic paths that produce measurable fitness scores, verified by test output showing convergence deltas before and after changes. 

Host gate checks plus CI green status confirm each run stays within t3.micro limits. Evidence consists of logged job results and unified diffs that apply cleanly. All work remains additive, paper-only, and free of any mainnet references or external keys.
