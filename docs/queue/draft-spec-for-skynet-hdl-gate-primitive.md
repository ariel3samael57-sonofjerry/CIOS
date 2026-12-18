# Draft Spec For Skynet Hdl Gate Primitive

<!-- drafted by the CIOS dev queue (job #7115, model tier large); merged on green CI, reported -->
## Draft spec for Skynet HDL gate primitives (ENGRES)

This document defines the specification for Skynet HDL gate primitives within the CIOS kernel. The implementation targets the ENGRES dimensional check module to validate hardware description language inputs. All work remains strictly on paper or testnet. No mainnet deployment, real wallets, live trading, or secret management is permitted. The system uses the cios-model with a fallback chain: gemini, then groq, then openrouter, then local inference.

The core requirement is real logic implementation. Stub functions, comment-only changes, or scaffolding diffs are rejected. The code must contain functional logic that performs dimensional validation on HDL gate definitions. Tests must be written to fail when the change is absent, ensuring the new logic is actively exercised. The host gate must pass, and CI must remain green before any merge.

Evidence for acceptance includes test output demonstrating the new logic execution and the unified diff showing the specific code changes. The diff must apply cleanly using git apply. Context lines must match the source exactly. If a patch fails to apply, it must be regenerated. Whole-file rewrites are prohibited unless the file is new and small.

The implementation must respect the t3.micro load guard. Local LLM inference must not run alongside evolve processes. The code should be minimal, avoiding redundant calls or extra prose. Every token must earn its place. The solution should be the smallest complete implementation. Do not weaken tests to hide failures. Change only the workflow or CI dependencies if needed. The final output must be a valid unified diff with complete hunks. This ensures the HDL gate primitives are robust, tested, and ready for integration into the Skynet kernel without introducing security risks or performance degradation.
