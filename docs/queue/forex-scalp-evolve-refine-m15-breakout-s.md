# Forex Scalp Evolve Refine M15 Breakout S

<!-- drafted by the CIOS dev queue (job #1619, model tier large); merged on green CI, reported -->
## Forex scalp evolve: refine M15 breakout sleeve to gate pass

The current M15 breakout sleeve remains in shadow mode. Recent 45-day walk-forward testing yielded 138 trades with a profit factor of 1.006 and expected value of 0.003R. This result fails the promotion gate, which requires a profit factor of at least 1.15 and expected value of at least 0.02R. Out-of-sample performance was positive in only one of three folds. The net profit of 5.72 dollars is effectively breakeven after accounting for spread and slippage.

Refinement efforts focus on several key areas. First, parameters will be tuned per pair. Historical data shows positive performance for USD_CHF, USD_JPY, and GBP_USD, while AUD_USD and USD_CAD show negative results. Second, entry logic will shift to a hybrid model using M15 setups and M5 triggers. Third, an economic calendar filter will exclude trades during high-impact news events. Fourth, a spread-regime filter will prevent entries when spreads exceed dynamic thresholds. Finally, the stop and target grid will be refined for better risk-reward ratios.

The next validation step involves a 90-day walk-forward test. The promotion bar remains unchanged. The strategy must achieve at least 80 trades, a profit factor of 1.15 or higher, expected value of 0.02R or higher, maximum drawdown of 6 percent or less, positive out-of-sample results in at least two of three folds, and no single pair accounting for more than 70 percent of trades. All metrics must be net of spread and slippage.

Development follows strict CIOS practices. No secrets are committed. Changes are additive only. The system remains in paper mode. PaperGuard and existing guards are untouched. The strategy stays in shadow mode until the gate passes or Adam explicitly overrides. This approach ensures stability and prevents premature deployment to live environments. The focus remains on robust statistical validation before any further progression.
