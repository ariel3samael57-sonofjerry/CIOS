# Paper History Study Of 2025 Eth Btc Basi

<!-- drafted by the CIOS dev queue (job #7498, model tier large); merged on green CI, reported -->
## Paper history study of 2025 ETH/BTC basis convergence

The study reviews convergence behavior in the ETH/BTC basis during 2025 using only public historical records. CIOS paper backtest components load the dataset and apply mean reversion logic through paper backtest routines. Multi objective paper fitness scores each run on profit, maximum drawdown, and regime stability. Walk forward validation splits the timeline into sequential windows to measure parameter robustness. Monte carlo robustness checks run repeated trials with varied seeds to quantify outcome variance. Paper regime detection flags shifts in volatility and adjusts thresholds accordingly. All processing stays within testnet boundaries and records results via journal logging. Fitness momentum oscillators and calmar weight functions further rank candidate parameter sets. The resulting metrics populate evolve fitness tables for later refinement. Public data inputs and paper only execution satisfy all documented constraints while producing reproducible convergence statistics.
