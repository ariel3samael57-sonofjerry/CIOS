# Draft Spec For Fixed Point Numerics With

<!-- drafted by the CIOS dev queue (job #10316, model tier large); merged on green CI, reported -->
## Draft spec for fixed-point numerics with unit tags in SEAL stdlib

This paper-only design adds fixed-point arithmetic with compile-time unit tags to the SEAL stdlib for CIOS version 0.99.0. The capability supports kernel modules that require exact decimal scaling and dimensional checks without floating-point hardware. All operations remain restricted to testnet and simulation environments. No mainnet activity, wallets, or live keys are involved at any stage.

The implementation uses a 64-bit base with configurable radix and attaches opaque tag types at the language level. Addition and multiplication enforce tag compatibility through static rules. Division and scaling preserve tags only when the operation is dimensionally valid. A fallback chain routes model queries through cios-model first, then gemini, groq, openrouter, and finally a local instance when remote endpoints are unavailable.

Real logic must reside in the target files. Tests must fail in the absence of the change. Host gate checks and CI must report green before any merge. Evidence consists of passing test output together with the exact unified diff that introduced the feature. The document stays within the 120-300 word limit and uses only plain ASCII punctuation.
