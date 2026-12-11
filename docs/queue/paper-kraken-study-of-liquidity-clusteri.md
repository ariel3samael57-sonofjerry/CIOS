# Paper Kraken Study Of Liquidity Clusteri

<!-- drafted by the CIOS dev queue (job #8332, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of liquidity clustering on major pairs

Paper Kraken examines liquidity clustering on major pairs through walk_forward_stability in kernel/paper_kraken.c. The module processes parameter windows on historical data only. Related paper modules supply supporting metrics: paper_backtest.c for mean-reversion checks, paper_fitness.c for multi-objective scoring, paper_mae.c for equity deviation, paper_risk.c for correlation limits, paper_slippage.c for depth replay, and paper_prune.c for profit-factor thresholds. All execution remains confined to test vectors and paper regimes. No live orders or mainnet paths exist. Kernel integration occurs via claim.c run_one and evolve.c fitness calculations. Acceptance requires passing host gate checks and CI green status on test_vectors. Output stays additive in docs and kernel sources. Evidence consists of test logs confirming metric stability across regime shifts.
