# Paper Report On Drawdown Clustering Duri

<!-- drafted by the CIOS dev queue (job #4456, model tier large); merged on green CI, reported -->
## Paper report on drawdown clustering during high VIX periods

Paper analysis of drawdown clustering relies on existing kernel modules for backtesting and risk evaluation. Files such as paper_backtest.c, paper_regime.c, paper_risk.c, paper_fitness.c, and fitness_calmar.c supply the required functions for regime detection, Kelly variants, and Calmar weighting. Monte carlo robustness checks from monte_carlo.c and strategy_robustness.c allow repeated simulation of high VIX windows without live execution. 

All runs remain confined to testnet or paper environments using the documented paper kraken harness and walkforward anchors. Drawdown sequences are measured through journal and observe structures already present in the kernel tree. Results feed into evolve fitness scoring to refine allocation weights under elevated volatility. No production assets or external keys are referenced. The approach stays additive and limited to the listed source modules for repeatable offline study.
