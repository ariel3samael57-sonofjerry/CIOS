# Draft Dataset Loader Contract For Experi

<!-- drafted by the CIOS dev queue (job #11810, model tier large); merged on green CI, reported -->
## Draft dataset loader contract for experiment tooling in AI lang

This paper-only research tooling spec defines a dataset loader contract for AI lang experiment runs inside CIOS. All work stays on testnet or simulated data. No mainnet access, wallets, keys, or live orders are permitted at any stage.

The loader integrates with cios-model through an explicit fallback chain: gemini first, then groq, openrouter, and local execution last. Each step must return usable tensors or structured records; empty or placeholder results cause immediate rejection.

Acceptance requires concrete logic inside the target module. Comment-only changes, scaffolding, or stub functions are disallowed. Tests must fail before the edit and pass after it. Host gate checks plus full CI must both report green. Evidence consists of captured test output plus the exact diff that produced the passing state.

The contract covers input validation, batch sizing, regime tagging, and deterministic replay. All paths remain additive. Existing kernel sources in kernel/ supply supporting primitives such as journal logging and memory tracking without modification to those files.
