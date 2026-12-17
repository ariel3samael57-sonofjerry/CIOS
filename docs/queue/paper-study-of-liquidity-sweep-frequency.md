# Paper Study Of Liquidity Sweep Frequency

<!-- drafted by the CIOS dev queue (job #15054, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep frequency 2025-2026

This paper-only krakenbot research examines liquidity sweep frequency patterns across 2025-2026 datasets. All work stays within paper or testnet bounds. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study relies on cios-model with the fallback chain of gemini, then groq, then openrouter, then local execution. Real logic resides in the target implementation rather than stubs or comments. Tests must fail without the applied change. Host gate checks and CI must both report green status before acceptance. Evidence consists of captured test output together with the exact diff that produced the result. The document records observed sweep intervals, regime shifts, and frequency statistics derived from replayed historical feeds. All calculations use fixed-point arithmetic inside the kernel sources. Output remains limited to verified paper metrics.
