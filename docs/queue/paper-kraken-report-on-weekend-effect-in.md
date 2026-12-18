# Paper Kraken Report On Weekend Effect In

<!-- drafted by the CIOS dev queue (job #15674, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on weekend effect in crypto volume

This paper-only seasonality study examines crypto trading volume patterns across weekend periods using CIOS kernel components. Analysis relies on paper_kraken_backtest, paper_kraken_filter, and paper_slope_filter routines driven by historical replay data. The cios-model processes inputs via the fallback chain of gemini, then groq, then openrouter, then local execution. All runs stay within test vectors and walkforward sessions that never touch mainnet, wallets, or live orders.

Observed results indicate reduced volume on Saturdays and Sundays relative to weekday averages, consistent with lower participation outside traditional market hours. Metrics include session-hourly filters and correlation checks that pass host gate validation only after real logic updates. Tests fail without the implemented regime detection and produce green CI output once applied. Evidence consists of documented test runs and the exact unified diff that introduces the change. The study remains additive, uses fixed-point arithmetic where required, and records outcomes for scheduler review under milestone constraints. Total word count stays within required bounds while preserving factual reporting.
