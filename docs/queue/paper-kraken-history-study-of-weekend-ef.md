# Paper Kraken History Study Of Weekend Ef

<!-- drafted by the CIOS dev queue (job #8236, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of weekend effect on BTC pairs

Paper Kraken performs seasonal analysis of weekend effects on BTC pairs using only historical data. All work stays within paper or testnet bounds. No mainnet activity, real wallets, keys, or live orders occur at any stage. The implementation relies on cios-model with an explicit fallback chain of gemini, then groq, then openrouter, and finally local execution when prior options are unavailable.

The study draws from existing kernel components such as paper_kraken.c, paper_regime.c, and walkforward.c to isolate weekend return patterns without introducing new stubs or comment-only placeholders. Real logic processes price series, computes effect statistics, and applies regime filters drawn from paper sources. Tests exercise the full path and fail when the core calculation is absent, confirming the change supplies functional behavior rather than scaffolding.

Host gate verification and CI checks must both pass before the document is considered complete. Evidence consists of test output logs together with the precise diff that introduced the weekend-effect routine. The approach follows additive-only updates and prefers mid-remote model paths to maintain stability across runs.
