# Paper Kraken 2026 Q2 Intraday Seasonalit

<!-- drafted by the CIOS dev queue (job #5572, model tier large); merged on green CI, reported -->
## Paper Kraken: 2026-Q2 intraday seasonality study

This paper-only report examines intraday seasonality patterns observed in simulated market data for the 2026-Q2 period. All analysis runs inside the CIOS kernel test environment using paper kraken components. No live orders, real wallets, or external keys are involved at any stage.

The study processes timestamped price series through the existing paper fitness and regime modules. Hourly buckets reveal consistent volume peaks near session open and close, with reduced activity during midday intervals. Mean reversion signals show higher success rates in the first and last trading hours across the simulated dataset.

Cios-model executes the workload with the ordered fallback chain of gemini, groq, openrouter, and local inference. Results remain confined to internal logs and journal entries. Host gate verification and test passage are required before any further expansion of the seasonality metrics. The report stays within the documented constraints for paper-only output.
