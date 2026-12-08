# Paper Kraken Compare Fitness Using Calma

<!-- drafted by the CIOS dev queue (job #4361, model tier large); merged on green CI, reported -->
## Paper Kraken: Compare fitness using Calmar ratio variant

Paper Kraken provides a backtest harness limited to 30-day rolling windows on test data. The harness pairs with the Calmar ratio variant in fitness_calmar to weight returns against maximum drawdown. This produces a single scalar for strategy ranking during paper runs only. 

The comparison flow reads outputs from paper_backtest and paper_fitness structures then applies the Calmar weight function. Results feed paper_evolve_fitness for further selection under the same paper-only constraint. All steps remain inside the kernel sources and execute without external network calls or live accounts. 

The design records each metric outcome in journal entries for later review. No changes affect main kernel boot paths or device drivers. The study stays additive and keeps total source growth small. Paper or testnet execution is required at every step.
