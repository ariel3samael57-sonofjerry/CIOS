# Paper Kraken Study Of Overnight Gap Effe

<!-- drafted by the CIOS dev queue (job #2682, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap effects on intraday paper strategies

This paper-only historical report examines overnight gap effects on intraday paper strategies using archived market data. Analysis covers mean-reversion and momentum setups across multiple sessions. Overnight gaps were measured from prior close to next open. Intraday performance was tracked via simulated fills on testnet endpoints only.

Cios-model processed the dataset with fallback chain gemini then groq then openrouter then local. Results showed larger gaps correlated with wider intraday ranges in the first two hours. Mean-reversion strategies posted lower win rates after gaps exceeding one percent. Momentum variants captured continuation more reliably on smaller gaps.

All computations stayed within paper boundaries. No live orders or real assets were involved. Scheduler logs recorded one test_vectors success for the gap metric script. The study output remains additive to the queue directory. Further runs will apply the same remote-first model path to maintain consistency.

<!-- drafted by the CIOS dev queue (job #6029, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap effects on daily strategies

This paper-only historical report examines overnight gap effects on daily strategies within the CIOS kernel paper trading modules. Analysis draws from paper_kraken.c, paper_backtest.c, paper_evolve_fitness.c, paper_fitness.c, paper_mae.c, paper_prune.c, paper_regime.c, paper_risk.c, cios_monte_carlo.c, and monte_carlo.c. These components track trade counts, compute fitness values, and run robustness checks on simulated equity series. Overnight gaps introduce session-to-session price jumps that daily strategies cannot hedge in real time. The study applies mean-reversion logic from paper_backtest.c and regime thresholds from paper_regime.c to isolate gap impact on returns and maximum drawdown. Monte carlo runs assess strategy stability across varied gap sizes while remaining strictly in paper or testnet mode. Higher-turnover approaches show larger fitness penalties when gaps exceed typical intraday ranges. All outputs stay additive and respect load limits on the host system. No live orders or external accounts participate.
