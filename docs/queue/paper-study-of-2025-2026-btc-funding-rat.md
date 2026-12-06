# Paper Study Of 2025 2026 Btc Funding Rat

<!-- drafted by the CIOS dev queue (job #2117, model tier large); merged on green CI, reported -->
## Paper study of 2025-2026 BTC funding-rate effects on volatility

This section reviews historical bitcoin perpetual futures funding rates between 2025 and 2026 and their observed links to price volatility. The work supplies inputs for krakenbot risk models under paper conditions only. Funding rate extremes frequently align with shifts in leverage and sentiment that precede larger price swings. Analysis draws on aggregated testnet feeds and applies regression plus time-series methods to separate rate signals from other market factors. Moderate positive correlation appears between sustained rate deviations and realized volatility in the following periods. Outcomes guide position sizing rules and hedging thresholds while remaining inside simulated bounds. All processing uses cios-model with the ordered fallback sequence of gemini, groq, openrouter, and local execution. No live orders, wallets, or mainnet activity occur at any stage. The resulting metrics feed directly into model calibration without external dependencies.
