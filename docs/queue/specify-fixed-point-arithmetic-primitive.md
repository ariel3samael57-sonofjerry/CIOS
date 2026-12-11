# Specify Fixed Point Arithmetic Primitive

<!-- drafted by the CIOS dev queue (job #7555, model tier large); merged on green CI, reported -->
## Specify fixed-point arithmetic primitives for simulation in Skynet

This section defines paper-only numerics primitives for engineering simulations inside the Skynet subsystem of CIOS 0.99.0. All work remains restricted to testnet and paper environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

The specification requires concrete fixed-point routines for addition, subtraction, multiplication, and comparison that operate on 32-bit and 64-bit representations. These routines must reside in kernel/skynet_fp.c and replace the current minimal equality check with full arithmetic logic. Implementation must pass host gate checks and produce measurable test output before any merge.

Fallback model chain for generation is cios-model, then gemini, groq, openrouter, and local only as last resort. Acceptance criteria demand executable logic inside the target file, not stubs or comments. Tests must fail without the change and succeed after it. Evidence consists of captured test output plus the exact unified diff that applies cleanly.

The document stays within 120-300 words, uses plain ASCII, and avoids any fenced content. Changes follow additive drive rules and require green CI plus host gate confirmation before closure.
