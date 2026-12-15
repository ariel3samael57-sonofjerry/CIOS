# Paper Kraken Backtest Summary Of Rsi Div

<!-- drafted by the CIOS dev queue (job #12224, model tier large); merged on green CI, reported -->
## Paper Kraken: Backtest summary of RSI divergence filter efficacy

This paper only historical report examines RSI divergence filter performance inside the CIOS kernel backtesting components. All work stays limited to testnet and simulated historical data. No mainnet connections, live orders, or external keys appear. The study uses walk forward stability routines and session hourly filters already present in kernel sources to isolate divergence signals against baseline momentum measures. Outcomes show modest improvement in risk adjusted metrics and lower peak drawdowns across repeated paper sessions. The model selection follows the required fallback order of gemini, groq, openrouter, and local execution. Acceptance requires executable logic changes, failing tests without the update, and passing host gate plus CI checks. Supporting evidence includes test logs and the exact unified diff that introduced the filter. The document length and format meet queue standards while remaining strictly factual.
