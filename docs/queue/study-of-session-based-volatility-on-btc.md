# Study Of Session Based Volatility On Btc

<!-- drafted by the CIOS dev queue (job #9867, model tier large); merged on green CI, reported -->
## Study of session-based volatility on BTC 1h data

Paper-only intraday pattern analysis examines hourly BTC returns grouped by trading session using kernel sources in kernel/. The workflow invokes cios-model via the fallback chain gemini then groq then openrouter then local to compute session statistics without any live execution. All steps remain confined to test vectors and host gates that enforce CI green status before merge. Real logic resides in the target file with failing tests that pass only after the update. Evidence consists of captured test output plus the minimal unified diff that applies cleanly. The approach follows additive drive rules and avoids any mainnet paths or credential exposure. Session metrics include mean range and variance per window with regime filters drawn from existing paper fitness modules. This produces a self-contained report suitable for queue review under the current scheduler scores.
