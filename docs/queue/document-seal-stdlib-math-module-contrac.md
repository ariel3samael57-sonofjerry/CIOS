# Document Seal Stdlib Math Module Contrac

<!-- drafted by the CIOS dev queue (job #14196, model tier large); merged on green CI, reported -->
## Document SEAL stdlib math module contract

This section defines the interface contract for the SEAL stdlib math module in CIOS version 0.99.0. The module supplies fixed-point and floating-point numerics for kernel components such as fitness evaluation, regime detection, and paper backtesting. All operations remain restricted to paper or testnet contexts. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

The contract requires real logic implementations inside the target files. Stub functions, comment-only sections, or scaffolding changes fail acceptance. Tests must demonstrate failure before the change and pass after it. Evidence consists of captured test output plus the exact unified diff that produced the result. Host gate checks and full CI runs must both report green status before merge.

Fallback model chain for generation is cios-model first, followed by gemini, groq, openrouter, and local only as last resort. Documents stay between 120 and 300 words, begin with a level-two heading, and use only plain ASCII punctuation. No code fences appear. Changes follow additive drive rules and avoid any overwrite of existing content.
