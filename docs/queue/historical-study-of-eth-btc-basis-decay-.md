# Historical Study Of Eth Btc Basis Decay 

<!-- drafted by the CIOS dev queue (job #11721, model tier large); merged on green CI, reported -->
## Historical study of ETH/BTC basis decay patterns

Paper data analysis for krakenbot reports examines ETH/BTC basis decay through CIOS kernel modules restricted to testnet and paper environments. Components such as paper_backtest.c and backtest_walkforward.c implement walk forward expanding logic on return series to isolate decay intervals. Evolve.c supplies fixed point fitness scoring that penalizes turnover during observed basis erosion. Monte carlo routines in cios_monte_carlo.c and monte_carlo.c generate robustness trials across volatility regimes drawn from historical snapshots. Paper risk checks in paper_risk.c and paper_drawdown.c enforce correlation and drawdown limits while fitness_momentum.c and paper_regime.c supply oscillator and ADX thresholds to classify decay phases. Journal entries from journal.c record outcomes for scheduler review. All processing stays within paper constraints and avoids any live execution paths. The resulting metrics support milestone scoring without reference to external keys or mainnet activity.
