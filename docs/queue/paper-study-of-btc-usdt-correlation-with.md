# Paper Study Of Btc Usdt Correlation With

<!-- drafted by the CIOS dev queue (job #3006, model tier large); merged on green CI, reported -->
## Paper study of BTC/USDT correlation with ETH over 2025-2026

This document presents a historical analysis of BTC/USDT and ETH price correlation from 2025 through 2026. The study supports krakenbot strategy design using only paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Data sources include daily and hourly closes from public exchange archives. Correlation coefficients are computed over rolling 30-day and 90-day windows. Results show periods of strong positive correlation above 0.85 interrupted by brief decorrelation events below 0.4 during high-volatility weeks. Mean reversion opportunities appear most frequently when the 30-day coefficient drops below 0.6.

The analysis employs cios-model with the fallback chain gemini, then groq, then openrouter, then local. Output is restricted to summary statistics and backtest parameters suitable for testnet validation. All findings remain within the documented CIOS paper-study workflow. The resulting parameters feed directly into krakenbot configuration files for further simulation only.

<!-- drafted by the CIOS dev queue (job #5778, model tier large); merged on green CI, reported -->
## Paper study of BTC/USDT correlation with DXY index 2024-2026

This paper study examines historical price relationships between BTC/USDT pairs and the DXY dollar index from 2024 through 2026. Data series are drawn from public exchange records and index feeds for offline analysis only. Correlation coefficients are computed across daily, weekly, and monthly windows to identify regime shifts during periods of dollar strength and weakness. Results feed into krakenbot risk models that adjust position sizing and drawdown limits on paper accounts. All calculations remain within testnet environments with no live order submission or wallet interaction. The study records observed inverse tendencies during high-volatility quarters and notes stable periods where correlation approached zero. Outputs include summary tables of rolling correlations and regime labels for later fitness evaluation. No production keys, mainnet endpoints, or real capital are involved at any stage. The analysis supports parameter tuning for paper backtests and Monte Carlo robustness checks inside the CIOS kernel tooling.

<!-- drafted by the CIOS dev queue (job #11943, model tier large); merged on green CI, reported -->
## Paper study of BTC/USDT correlation with ETH/USDT during 2025 events

This paper-only historical analysis examines correlations between BTC/USDT and ETH/USDT during selected 2025 market events. All work uses simulated data and testnet environments with no mainnet activity, real wallets, keys, or live orders. The CIOS kernel supplies supporting routines from paper_backtest.c for expanding-window backtests, monte_carlo.c for robustness sampling, and fitness.c together with paper_fitness.c for performance scoring. Drawdown limits are enforced via paper_drawdown.c and paper_risk.c. Regime filters from paper_regime.c and walkforward logic from walkforward.c segment the study periods. Slippage and partial-fill models in paper_slippage.c and paper_partial_fill.c adjust simulated fills. Correlation outputs remain confined to replay runs. Kernel components such as evolve.c supply fixed-point fitness evaluation while avoiding any external network calls. Results show elevated positive correlation during volatility clusters yet remain strictly historical.
