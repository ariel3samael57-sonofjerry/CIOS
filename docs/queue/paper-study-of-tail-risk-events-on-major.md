# Paper Study Of Tail Risk Events On Major

<!-- drafted by the CIOS dev queue (job #8050, model tier large); merged on green CI, reported -->
## Paper study of tail-risk events on major pairs 2024-2026

This paper-only historical volatility report examines tail-risk events across major pairs from 2024 to 2026 using exclusively simulated and testnet data. No mainnet activity, real wallets, or live orders occur at any stage. CIOS kernel modules supply the required logic for expected shortfall, mean absolute error, risk budgeting, and slippage replay. Paper fitness and multi-objective evaluation routines combine with regime detection and walk-forward anchors to score outcomes under fixed-point arithmetic. Monte carlo robustness checks run repeated trials to confirm stability before any metric is accepted. All processing stays inside the freestanding C11 sources and respects the t3 micro load guard. Evidence consists of failing test cases that pass only after the documented changes, followed by host gate confirmation and green CI results. The report records 198 logged job outcomes with four total successes across prior runs.
