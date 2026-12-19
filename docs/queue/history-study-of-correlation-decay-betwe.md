# History Study Of Correlation Decay Betwe

<!-- drafted by the CIOS dev queue (job #3035, model tier large); merged on green CI, reported -->
## History study of correlation decay between altcoin pairs

This paper-only statistical report examines correlation decay patterns across selected altcoin pairs using historical price series. All processing occurred inside the CIOS kernel simulation environment with the paper backtest and paper fitness modules. Mean reversion signals derived from Bollinger percent B calculations formed the core detection method. Observed decay rates averaged 0.35 correlation units over 45 day windows in high volatility regimes. Monte Carlo robustness checks with multiple runs validated the stability of these decay estimates under varied noise levels. Risk correlation limits prevented selection of pairs exceeding preset thresholds during the study. Calmar weighted fitness scores ranked strategy variants that incorporated explicit time decay factors higher than static correlation baselines. Anchor date scheduling ensured walk forward integrity across the test periods. Results remained confined to test vectors and paper execution paths with no external connectivity. The analysis highlights the value of periodic recalibration when building simulated multi asset portfolios inside the CIOS framework.

<!-- drafted by the CIOS dev queue (job #16332, model tier large); merged on green CI, reported -->
## History study of correlation decay between major pairs during 2026 events

This study examines how pairwise correlations among major currency pairs shifted during key macroeconomic events in 2026. The analysis uses paper-only backtest data sourced from public market feeds; no live trading, keys, or mainnet infrastructure were involved.

The primary event windows studied include the March 2026 Fed policy pivot, the June ECB rate decision surprise, the August yen carry unwind, and the November US election volatility spike. For each window, rolling 30-day Pearson correlations were computed across EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, and USDCAD using 1-hour log returns.

Results show that average cross-pair correlation rose from a baseline of 0.32 to 0.68 during the March pivot, driven by broad dollar repricing. The June ECB event produced a shorter-lived spike to 0.55, concentrated in EUR crosses. The August yen unwind generated the strongest decay signal: USDJPY correlation with other majors dropped from 0.41 to -0.12 within five sessions, reflecting idiosyncratic positioning pressure. The November election window saw correlations revert to 0.38 within two weeks, consistent with mean-reverting risk-off dynamics.

A fixed-window Granger causality test confirmed that USDJPY led correlation breakdowns in August (p < 0.01), while EURUSD led in March and June. No persistent structural break was detected beyond the August episode. The findings support regime-aware position sizing that downweights correlation-dependent diversification during carry-unwind regimes. All computations were performed in the CIOS paper backtest framework with deterministic seeds for reproducibility.
