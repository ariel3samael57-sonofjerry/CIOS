# Draft Interface Spec For Ai Lang To Test

<!-- drafted by the CIOS dev queue (job #13517, model tier large); merged on green CI, reported -->
## Draft interface spec for AI lang to testnet SC generator

This section defines the interface between AI lang contracts and the testnet smart-contract generator in CIOS 0.99.0. All operations remain restricted to paper or testnet environments. No mainnet access, real wallets, keys, or live orders are permitted at any stage.

The generator invokes cios-model first. On failure it falls back to gemini, then groq, then openrouter, and finally a local instance. Each call supplies only the minimal contract skeleton and required test vectors. The resulting output must contain executable logic inside the target file rather than stubs or comments.

Acceptance requires that relevant tests fail before the change and pass after it. Host gate checks and full CI must report green. Evidence consists of captured test output together with the exact unified diff that produced the passing state. Documents stay between 120 and 300 words, begin with a level-two heading, and contain only plain ASCII punctuation without any fenced blocks.
