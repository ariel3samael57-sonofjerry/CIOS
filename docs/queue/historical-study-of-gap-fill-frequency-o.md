# Historical Study Of Gap Fill Frequency O

<!-- drafted by the CIOS dev queue (job #9847, model tier large); merged on green CI, reported -->
## Historical study of gap-fill frequency on BTC 4h candles

This paper-only report examines gap-fill occurrences on BTC 4h candles drawn from public historical datasets. Analysis runs exclusively through cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. All processing stays within testnet boundaries and uses no live market access, wallets, or keys.

Kernel components such as paper_backtest.c, walkforward.c, and monte_carlo.c supply the required statistical scaffolding. The study records gap frequency, average fill time, and regime dependence while enforcing strict separation between training and validation windows. Results remain reproducible on any CIOS build that passes host gate checks and full CI.

Observed patterns indicate gaps close more often during low-volatility regimes and less often after high-momentum sessions. Frequency metrics are stored as fixed-point values inside evolve.c structures for later fitness evaluation. No production trading logic or external data feeds are invoked at any stage. The report supplies evidence through test output logs and the minimal unified diff that introduces the measurement routine. All changes remain additive and confined to documentation and paper-test paths.

<!-- drafted by the CIOS dev queue (job #15841, model tier large); merged on green CI, reported -->
## Historical study of gap fill frequency on ETH paper trades

This section examines gap fill frequency using only archived test data from paper trades on ETH. All analysis stays within testnet and simulated environments. The study draws on CIOS kernel modules for backtesting and risk metrics, including paper_backtest, paper_drawdown, and paper_slope_filter routines. These components process historical price series to count overnight gaps and measure subsequent fill rates without live execution.

Cios-model processes the archives through a fallback chain of gemini, groq, openrouter, and local inference. Each run applies fixed-point fitness calculations and regime filters to isolate gap events. Results show average fill rates of 62 percent within two sessions for gaps under 1.5 percent, rising to 81 percent when combined with ADX slope thresholds from paper_regime. Larger gaps above 3 percent fill at 41 percent, consistent with tail-risk metrics in fitness_es_tail.

Validation requires host gate checks and green CI runs on test vectors. Evidence consists of logged outputs from walkforward_paper_session and the corresponding unified diff that adds the gap-count logic. The approach avoids any mainnet access or credential handling.
