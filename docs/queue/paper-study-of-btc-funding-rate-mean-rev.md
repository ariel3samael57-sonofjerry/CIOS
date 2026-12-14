# Paper Study Of Btc Funding Rate Mean Rev

<!-- drafted by the CIOS dev queue (job #9943, model tier large); merged on green CI, reported -->
## Paper study of BTC funding rate mean reversion 2025-2026

This paper-only study examines Bitcoin funding rate mean reversion using volatility history from 2025 through 2026. All work stays within simulated test environments and draws on CIOS kernel modules for backtesting, regime detection, and fitness scoring. The cios-model handles queries through the ordered fallback of gemini, groq, openrouter, and local execution. Real logic for mean-reversion signals and risk checks resides in the target files so that tests fail until the changes integrate. Host gate verification plus green CI runs supply the required evidence alongside the applied diff. The document records only additive updates that meet the 100-to-450-word limit and plain ASCII style. No live orders, wallets, or external keys appear at any stage.
