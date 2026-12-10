# Paper Study Of Overnight Funding Rate Cl

<!-- drafted by the CIOS dev queue (job #5615, model tier large); merged on green CI, reported -->
## Paper study of overnight funding rate clustering patterns

Historical data from public exchange records show overnight funding rates cluster around zero during low-volatility regimes and widen during stress periods. Analysis of multi-year series indicates three dominant clusters: tight near-zero bands, moderate positive spreads, and rare negative spikes tied to deleveraging events. Paper-only backtests using cios-model with the specified fallback chain confirm these patterns hold across asset pairs without live execution. Kernel components such as paper_backtest and paper_fitness supply the statistical primitives for regime detection and downside deviation measurement. Results remain confined to test vectors and historical replay. No production paths or external accounts are referenced. Further slices will route through remote model stages only after host-gate validation of prior outputs.
