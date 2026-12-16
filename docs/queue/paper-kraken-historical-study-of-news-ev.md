# Paper Kraken Historical Study Of News Ev

<!-- drafted by the CIOS dev queue (job #14564, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of news-event volatility spikes

This section describes a paper-only historical analysis of volatility spikes caused by news events. The work runs inside the CIOS kernel using the paper kraken backtest path and processes archived price and event data only. All runs stay on testnet with no live orders, wallets, or external keys. Input handling uses the cios-model through the ordered fallback of gemini, groq, openrouter, and local execution. The core logic matches event timestamps to return series, measures spike size, and updates regime and drawdown scores. Acceptance requires that the detection routine contain executable steps rather than comments or stubs. Tests must fail when the routine is removed, and both host gate and CI must pass with matching output logs. The resulting document records the test evidence and the exact change that added the functional path.
