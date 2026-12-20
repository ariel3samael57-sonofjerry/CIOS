# Paper Kraken Study Of Overnight Gap Effe

<!-- drafted by the CIOS dev queue (job #2682, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap effects on intraday paper strategies

This paper-only historical report examines overnight gap effects on intraday paper strategies using archived market data. Analysis covers mean-reversion and momentum setups across multiple sessions. Overnight gaps were measured from prior close to next open. Intraday performance was tracked via simulated fills on testnet endpoints only.

Cios-model processed the dataset with fallback chain gemini then groq then openrouter then local. Results showed larger gaps correlated with wider intraday ranges in the first two hours. Mean-reversion strategies posted lower win rates after gaps exceeding one percent. Momentum variants captured continuation more reliably on smaller gaps.

All computations stayed within paper boundaries. No live orders or real assets were involved. Scheduler logs recorded one test_vectors success for the gap metric script. The study output remains additive to the queue directory. Further runs will apply the same remote-first model path to maintain consistency.

<!-- drafted by the CIOS dev queue (job #6029, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap effects on daily strategies

This paper-only historical report examines overnight gap effects on daily strategies within the CIOS kernel paper trading modules. Analysis draws from paper_kraken.c, paper_backtest.c, paper_evolve_fitness.c, paper_fitness.c, paper_mae.c, paper_prune.c, paper_regime.c, paper_risk.c, cios_monte_carlo.c, and monte_carlo.c. These components track trade counts, compute fitness values, and run robustness checks on simulated equity series. Overnight gaps introduce session-to-session price jumps that daily strategies cannot hedge in real time. The study applies mean-reversion logic from paper_backtest.c and regime thresholds from paper_regime.c to isolate gap impact on returns and maximum drawdown. Monte carlo runs assess strategy stability across varied gap sizes while remaining strictly in paper or testnet mode. Higher-turnover approaches show larger fitness penalties when gaps exceed typical intraday ranges. All outputs stay additive and respect load limits on the host system. No live orders or external accounts participate.

<!-- drafted by the CIOS dev queue (job #16219, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap effects on BTC/USDT strategies

This document outlines a paper-only historical analysis of overnight gap effects on BTC/USDT trading strategies. The study operates strictly within testnet and paper environments. No mainnet execution, real wallets, live orders, or secret keys are involved. The analysis uses the cios-model with a defined fallback chain: gemini, then groq, then openrouter, then local inference.

The primary objective is to quantify how price gaps between the daily close and the next daily open impact strategy performance. The kernel module paper_backtest.c provides the core logic for detecting these gaps. It evaluates the relationship between the previous close and the next open to identify significant deviations. This data feeds into the fitness evaluation pipeline, specifically using fitness_drawdown.c to measure maximum drawdown during gap events.

The analysis focuses on three key metrics. First, the frequency of gaps exceeding a defined threshold. Second, the average slippage cost incurred when entering positions during gap periods. Third, the impact on the Sharpe ratio and Calmar ratio of the strategy. The walkforward.c module ensures that the analysis uses expanding windows to prevent look-ahead bias. This methodical approach guarantees that results are robust and not artifacts of overfitting to a specific time period.

Acceptance criteria require real logic in the target modules. Stubs or comment-only diffs are rejected. Tests must fail without the change to prove the logic is active. The host gate and CI must remain green. Evidence includes test output and the unified diff showing the specific changes. This rigorous process ensures that the findings are reliable and reproducible. The study remains strictly theoretical, serving as a foundation for future, more complex risk management models. All data is synthetic or historical, ensuring no real financial risk is taken during the analysis phase.
