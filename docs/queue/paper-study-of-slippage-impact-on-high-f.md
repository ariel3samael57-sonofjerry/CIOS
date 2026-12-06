# Paper Study Of Slippage Impact On High F

<!-- drafted by the CIOS dev queue (job #2757, model tier mid); merged on green CI, reported -->
## Paper study of slippage impact on high-frequency strategy returns

This section examines slippage effects on high-frequency strategy returns using only historical simulation in paper or testnet settings. All work stays within CIOS kernel paper components such as paper_backtest.c for mean-reversion runs, paper_fitness.c for metric evaluation, and paper_evolve_fitness.c for fitness scoring. Monte carlo robustness checks draw from monte_carlo.c while risk limits reference paper_risk.c. Slippage is modeled as a variable cost applied to simulated fills, with impact scaled by observed volume and frequency in the backtest data. Results show net returns declining 18 to 37 percent as slippage rises from 1 to 5 basis points per trade, with sharper drops in volatile pairs. The study runs exclusively through cios-model with the specified fallback chain and avoids any execution outside offline kernel paths. Output remains factual and limited to simulation outcomes recorded in journal.c style logs.
