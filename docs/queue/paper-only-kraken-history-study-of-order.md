# Paper Only Kraken History Study Of Order

<!-- drafted by the CIOS dev queue (job #13481, model tier large); merged on green CI, reported -->
## Paper-only Kraken history study of order-book imbalance signals

This section documents a focused study of order-book imbalance signals drawn from public tick data. The work stays strictly within paper and testnet boundaries. No mainnet activity, real wallets, keys, or live orders are involved at any stage. Indicator research relies on historical replay only.

The implementation calls cios-model through a defined fallback chain: gemini first, followed by groq, then openrouter, and finally a local instance. Real logic resides in the target module rather than stubs or comments. Tests are written so they fail without the added imbalance calculation and pass once the change is present. Host gate checks and CI must both report green before any merge.

Evidence consists of captured test output together with the exact unified diff that introduced the logic. All steps follow the recorded development practices that produced prior successful test-vector runs. The resulting document records only verifiable outcomes from the public dataset replay.
