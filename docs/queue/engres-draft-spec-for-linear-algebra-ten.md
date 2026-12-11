# Engres Draft Spec For Linear Algebra Ten

<!-- drafted by the CIOS dev queue (job #8443, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for linear algebra tensor ops in CIOS languages

ENGRES provides a minimal dimensional check for tensor operations inside the CIOS kernel. The existing implementation in kernel/engres.c spans five lines and performs basic validation only. This leaves a documented capability gap for full linear algebra tensor support required by the STEM research kit. All work remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, or live services permitted. Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, and local execution. Acceptance requires real logic changes that pass host gate review plus CI, supported by failing test evidence before the patch and passing output after. The change must be the smallest complete addition that enables the requested tensor operations without stubs or scaffolding.
