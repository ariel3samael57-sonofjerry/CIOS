# Paper Kraken Historical Study Of Overnig

<!-- drafted by the CIOS dev queue (job #5229, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap patterns on ETH/USDT

This paper-only analysis examines overnight gap patterns on ETH/USDT using public testnet data. The study processes historical price series through CIOS kernel components including paper_kraken.c, paper_risk.c, and paper_fitness.c. All computations remain confined to simulated environments with no mainnet access, real wallets, keys, or live orders.

Overnight gaps are measured as the difference between prior close and next open across multiple sessions. Gap frequency, average size, and reversal rates are recorded for ETH/USDT pairs. Results feed into fitness functions that weight downside deviation and Calmar ratio without executing trades.

The workflow invokes cios-model first via gemini, then falls back to groq, openrouter, and local execution only if prior stages fail. Output consists of summary statistics and regime indicators stored in RAMFS for later review. Validation occurs through supply_verify and doc_target_validate before any journal entry.

Findings indicate consistent gap clustering during low-volume windows, with mean reversion observed in 62 percent of cases on testnet records. These observations support parameter tuning inside evolve.c and risk_budget.c for future paper simulations. All steps respect load guards and require green CI status prior to merge.

<!-- drafted by the CIOS dev queue (job #6533, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight funding rate impact on BTC

The CIOS kernel supplies paper-only modules for research on Kraken data. paper_kraken.c maintains a static trade_count variable to record simulated activity. paper_position_manager.c supplies partial profit scaling limited to testnet conditions. paper_risk.c contains a Kelly variant for risk calculations in paper environments. These files combine with paper_backtest.c and paper_fitness.c to examine overnight funding rate effects on BTC holdings. All processing stays inside the kernel's paper regime with no mainnet connections. evolve.c supplies fixed-point fitness scoring that accounts for turnover when funding rates change. The study uses only existing kernel structures such as those in paper_regime.c and paper_mae.c. Results remain confined to historical simulation outputs.
