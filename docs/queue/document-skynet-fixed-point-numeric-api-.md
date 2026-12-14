# Document Skynet Fixed Point Numeric Api 

<!-- drafted by the CIOS dev queue (job #9872, model tier large); merged on green CI, reported -->
## Skynet Fixed Point Numeric API Contract

The Skynet fixed point numeric API defines equality and comparison primitives for numeric stability inside the kernel. All usage remains restricted to paper or testnet contexts. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. Model selection follows the ordered fallback chain of gemini, groq, openrouter, and local execution when required. Acceptance criteria demand complete functional logic in the target source rather than stubs or comment placeholders. Tests must fail before the change is introduced. Both host gate checks and continuous integration must complete with green status. Evidence consists of captured test output paired with the exact diff that produced the result. The contract centers on deterministic behavior for fixed point values to support downstream kernel modules without introducing numeric drift.
