# Paper Study Of Intraday Seasonality On 2

<!-- drafted by the CIOS dev queue (job #13530, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on 2026-Q2 data

This report examines intraday seasonality patterns from 2026-Q2 datasets under strict paper conditions. All processing occurs inside the CIOS kernel using fitness, regime, and walk-forward modules. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The cios-model executes with a fallback chain of gemini, then groq, then openrouter, then local execution. Metrics track drawdown limits, momentum signals, and session-hour filters to isolate recurring hourly effects. Validation demands real logic changes that cause tests to fail without them, followed by host gate approval and green CI results. Evidence includes test output logs and the exact diff that introduced the logic. The study stays additive and limited to simulation files. Patterns observed show consistent intraday volume and volatility clusters during defined windows. Further runs remain confined to testnet environments only.
