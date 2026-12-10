# Paper Kraken Volume Weighted Average Pri

<!-- drafted by the CIOS dev queue (job #6631, model tier large); merged on green CI, reported -->
## Paper Kraken: Volume-weighted average price deviation study

This module performs paper-only historical analysis of volume-weighted average price signals inside the CIOS kernel. All computations run against recorded market data sets with no connection to live exchanges. The implementation follows the required fallback chain through cios-model instances, first attempting gemini, then groq, then openrouter, and finally a local path when prior stages are unavailable.

The study measures deviation between observed trade prices and computed VWAP values over fixed windows. Results feed into downstream paper fitness and risk routines without generating orders or positions. Acceptance requires executable logic that produces measurable outputs, passing host gate checks and CI verification. Evidence consists of test logs confirming failure before the change and success afterward, plus the exact unified diff that introduced the working path.

No mainnet activity, real wallets, keys, or live trading occurs at any stage. The design stays within testnet and historical boundaries to support repeatable evaluation of signal quality.
