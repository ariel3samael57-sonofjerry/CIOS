# Ai Lang Closed Loop Compiler Gate Decisi

<!-- drafted by the CIOS dev queue (job #6973, model tier large); merged on green CI, reported -->
## AI lang: closed-loop compiler gate decision doc

This decision slice covers the closed-loop compiler gate for AI lang contracts inside the CIOS kernel. All activity stays limited to paper and testnet settings with no mainnet, wallets, keys, or live orders permitted at any stage. The primary model is cios-model. When needed the chain falls back first to gemini, then groq, then openrouter, and finally a local instance. Acceptance demands real functional logic placed in the target file. Stubs, comment placeholders, or scaffolding changes do not qualify. Tests must fail in the absence of the change. The host gate plus full CI run must both reach green status before the item is considered complete. Evidence consists of captured test output together with the exact diff that produced the passing state. The approach selects the smallest set of edits that satisfy these conditions while preserving existing kernel behavior on all supported architectures.
