# Paper History Study Of Volume Profile On

<!-- drafted by the CIOS dev queue (job #15260, model tier large); merged on green CI, reported -->
## Paper history study of volume profile on SOL pairs

This section records krakenbot indicator research limited to paper and testnet environments. Volume profile analysis on SOL pairs draws from historical replay data only. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study uses cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution when needed. Real logic resides in the target implementation rather than stubs or comments. Tests are constructed to fail without the documented change, and both host gate and CI must report green before acceptance. Evidence consists of captured test output together with the exact unified diff that produced the result. All steps remain additive within the documented queue file. The approach follows established CIOS practices of minimal complete solutions and verified application of changes.
