# History Study Of Btc Usdt Order Book Imb

<!-- drafted by the CIOS dev queue (job #16039, model tier large); merged on green CI, reported -->
## History study of BTC/USDT order book imbalance signals

This section records a paper-only examination of historical BTC/USDT order book imbalance signals inside the CIOS kernel. The work extends krakenbot components for testnet use only. Relevant sources include kernel/paper_ob_imbalance.c for prediction logic, kernel/paper_ob_imbalance.c for imbalance calculations, and kernel/walkforward.c for regime-aware backtesting. Additional support comes from kernel/fitness_drawdown.c and kernel/paper_drawdown.c to measure drawdown impact on imbalance-derived entries.

The study processes historical depth snapshots through fixed-point arithmetic to avoid floating point variance across arches. It records signal frequency, correlation with subsequent price moves, and interaction with session filters in kernel/session_filter.c. All runs stay within the evolve fitness framework in kernel/evolve.c and the paper risk limits in kernel/paper_risk.c. No live orders, keys, or mainnet endpoints are referenced.

Results feed into the scheduler scores for kind test_vectors and milestone M6. The document remains additive only and targets CI green status after host gate review.
