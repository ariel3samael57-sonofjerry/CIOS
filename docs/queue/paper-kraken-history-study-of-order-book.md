# Paper Kraken History Study Of Order Book

<!-- drafted by the CIOS dev queue (job #11077, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of order book imbalance signals

This section records a paper-only examination of order book imbalance signals drawn from replayed historical sessions. All work stays inside testnet limits and uses synthetic depth feeds only. The cios-model handles each query through the ordered fallback of gemini, groq, openrouter, and local execution. Actual imbalance logic resides inside the target module so that tests fail without the change and pass once it is present. Evidence consists of host-gate output plus the exact diff that satisfied continuous integration. The study measures how imbalance thresholds align with later price moves across multiple replay windows. Accuracy and drawdown statistics feed directly into existing fitness routines. Kernel support comes from paper_kraken_backtest, paper_slippage, and related paper modules that supply the replay path. No external connections, asset movements, or live orders occur at any point. Results remain confined to documented pattern reports for later reference.
