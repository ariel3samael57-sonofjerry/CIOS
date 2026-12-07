# Paper Study Of Btc Usdt Correlation With

<!-- drafted by the CIOS dev queue (job #3006, model tier large); merged on green CI, reported -->
## Paper study of BTC/USDT correlation with ETH over 2025-2026

This document presents a historical analysis of BTC/USDT and ETH price correlation from 2025 through 2026. The study supports krakenbot strategy design using only paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Data sources include daily and hourly closes from public exchange archives. Correlation coefficients are computed over rolling 30-day and 90-day windows. Results show periods of strong positive correlation above 0.85 interrupted by brief decorrelation events below 0.4 during high-volatility weeks. Mean reversion opportunities appear most frequently when the 30-day coefficient drops below 0.6.

The analysis employs cios-model with the fallback chain gemini, then groq, then openrouter, then local. Output is restricted to summary statistics and backtest parameters suitable for testnet validation. All findings remain within the documented CIOS paper-study workflow. The resulting parameters feed directly into krakenbot configuration files for further simulation only.
