# Paper Study Of Cross Exchange Arbitrage 

<!-- drafted by the CIOS dev queue (job #5424, model tier large); merged on green CI, reported -->
## Paper study of cross-exchange arbitrage spreads

This section examines historical spread analysis for cross-exchange arbitrage using only paper and testnet environments. All work remains confined to simulated data feeds and offline records. No live orders, real wallets, or production keys are involved at any stage.

The study begins with cios-model under the specified fallback chain of gemini, groq, openrouter, and local execution. Each run processes archived tick data to measure bid-ask differentials across venue pairs. Metrics include mean spread width, duration of profitable windows, and slippage estimates derived from historical volume.

Results feed into existing paper backtest modules for validation. Output consists of summary tables and regime classifications that update the risk budget allocator. All steps require host gate clearance and test passage before any further expansion. The approach favors measured remote model calls over immediate local shortcuts to maintain consistency with prior ledger entries. Total length stays within documented bounds while preserving plain factual reporting.
