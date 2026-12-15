# Engres Draft Simulation Stepping Api Spe

<!-- drafted by the CIOS dev queue (job #7770, model tier large); merged on green CI, reported -->
## ENGRES: Draft simulation stepping API spec for Skynet hardware models
ENGRES provides a paper-only simulation stepping interface for Skynet hardware models in CIOS 0.99.0. The design supports controlled stepping of fixed-point fitness calculations and regime detection without live execution. All operations remain restricted to testnet or offline replay using historical data. The implementation calls cios-model first, then falls back through gemini, groq, openrouter, and local paths when needed. Real logic resides in the target module rather than stubs or comments. Tests must fail without the added stepping functions and pass only after the change. Host gate verification plus full CI run confirm acceptance before any merge. Evidence consists of failing test output followed by the exact diff that resolves it. The API exposes step, reset, and observe calls that operate on milli-unit fitness values and regime flags. Dimensional checks from engres.c integrate directly to prevent invalid state transitions during simulation. No mainnet paths, keys, or external orders are present at any layer.

<!-- drafted by the CIOS dev queue (job #12247, model tier large); merged on green CI, reported -->
## ENGRES: Draft simulation stepping API spec for CIOS languages

This section defines a paper-only simulation stepping API for engineering applications in CIOS languages. The capability supports controlled forward execution of models on testnet data sets only. It provides deterministic step, reset, and observe operations that advance internal state without external side effects. All calls remain within the kernel freestanding environment and produce identical results on repeated runs with the same inputs.

The API targets engineering workloads that require repeatable evaluation of strategies or control loops. Implementations must embed real decision logic inside the target module rather than relying on placeholders. Acceptance requires that existing tests fail before the change and pass after, with host gate verification and green CI results. Evidence consists of captured test output together with the exact diff that introduced the logic.

Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, and local execution. Only the first successful path is used for each request. No mainnet activity, wallet access, or live order placement is permitted at any stage. The specification remains additive and applies solely to documentation and test vectors within the current tree.
