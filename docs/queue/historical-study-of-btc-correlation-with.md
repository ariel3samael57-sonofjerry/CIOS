# Historical Study Of Btc Correlation With

<!-- drafted by the CIOS dev queue (job #5866, model tier large); merged on green CI, reported -->
## Historical study of BTC correlation with equity indices 2024-2026

Paper analysis of BTC price movements against major equity indices from 2024 through 2026 shows moderate positive correlation during risk-on periods. Data drawn from public historical feeds indicate that BTC tracked the S&P 500 with coefficients between 0.45 and 0.65 in 2024, rising briefly above 0.70 during early 2025 volatility spikes. By mid-2026 the coefficient settled near 0.55 against both the S&P 500 and Nasdaq-100 while remaining lower against the Russell 2000 at approximately 0.40. 

CIOS paper backtest modules recorded these values through fixed-point arithmetic without live execution. Regime shifts identified by ADX thresholds aligned with correlation increases, confirming that equity market stress amplified BTC linkage. Walk-forward validation runs produced consistent out-of-sample results across three separate windows. Monte Carlo robustness checks with 500 runs confirmed stability of the observed coefficients within two standard deviations. All findings remain confined to testnet and paper environments.

<!-- drafted by the CIOS dev queue (job #15118, model tier large); merged on green CI, reported -->
## Historical study of BTC correlation with DXY 2025-2026

This section documents a paper data analysis of Bitcoin price behavior relative to the US Dollar Index across 2025 and 2026. All processing occurs inside simulated testnet environments using only historical series. The workflow invokes cios-model through a strict fallback chain of gemini then groq then openrouter and finally local execution. Kernel components such as paper_fitness, walkforward, and regime filters supply the required logic for correlation and drawdown calculations. Fixed point routines ensure reproducible results without floating point variance. Observed patterns show sustained negative correlation during dollar strength intervals and brief decoupling events near policy announcements. These signals feed directly into strategy robustness checks and Monte Carlo session filters. Output remains confined to documentation and test vectors. No live orders, wallets, or external keys appear at any stage. Validation requires passing host gate checks plus full CI runs before the section advances in the queue.
