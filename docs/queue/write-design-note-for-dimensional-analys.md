# Write Design Note For Dimensional Analys

<!-- drafted by the CIOS dev queue (job #2607, model tier large); merged on green CI, reported -->
## Design Note for Dimensional Analysis in CIOS Numerics

Dimensional analysis addresses unit consistency gaps observed in prior engineering applications that produced silent numeric errors during backtests and fitness scoring. The note outlines integration into CIOS numerics paths such as paper fitness, Monte Carlo robustness, and risk correlation checks. All work remains restricted to paper or testnet environments with no mainnet exposure or live assets involved.

Implementation favors additive changes only within existing kernel modules that handle numeric routines. A cios-model call initiates the design with fallback to gemini, then groq, then openrouter, and finally local execution if needed. The approach ensures every added check earns its place by preventing dimension mismatches without introducing redundant code paths or extra runtime overhead.

Validation occurs through test vectors that confirm unit tracking across arithmetic operations. Changes follow unified diff format for direct application and respect load limits on constrained hardware. This closes the identified gap while maintaining strict separation between documentation and any executable artifacts.

<!-- drafted by the CIOS dev queue (job #15669, model tier large); merged on green CI, reported -->
## Design Note for Dimensional Analysis in SEAL

SEAL requires a paper-only dimensional analysis module to validate tensor shapes and units during language capability checks. The module must embed real logic inside the target file rather than stubs or comments. It will accept input vectors from cios-model calls and apply strict checks for rank, stride, and unit consistency before any downstream operation proceeds.

Fallback order for model access remains gemini then groq then openrouter then local. All runs stay restricted to testnet or paper environments with no mainnet exposure or live keys. The implementation adds a single function that returns a boolean pass or fail together with an error code for mismatched dimensions.

Tests must exercise the new logic directly so that removal causes immediate failure. Host gate verification plus full CI green status serve as acceptance evidence. Output includes captured test results and the exact unified diff that introduced the change. The design avoids any scaffolding and keeps total source growth minimal while satisfying the documented acceptance criteria.

<!-- drafted by the CIOS dev queue (job #13960, model tier tiny); merged on green CI, reported -->
## Write design note for dimensional analysis in AI lang contracts

This document outlines the implementation of dimensional analysis for the names units feature within AI language contracts. The system operates strictly in paper or testnet environments. Mainnet access, real wallets, live trading, and secret management are explicitly prohibited. The design ensures that all unit conversions and name mappings are validated against a strict dimensional schema before execution.

The core logic resides in the target AI language module. It rejects any contract definition that lacks explicit unit declarations for all named variables. This prevents ambiguous calculations where physical quantities are treated as dimensionless scalars. The implementation uses a fallback chain for model inference. The primary backend is gemini. If gemini fails or times out, the system automatically fails over to groq. If groq is unavailable, it attempts openrouter. Finally, it falls back to local inference. This chain ensures resilience without exceeding configured timeout caps.

The patch introduces a new validation function that parses contract metadata. It checks for unit consistency across all operations. For example, adding velocity to acceleration is rejected. The function returns a specific error code for each dimensional mismatch. This allows the CI pipeline to fail fast with clear diagnostics. The change is not a stub. It contains complete logic for parsing, validating, and reporting dimensional errors.

Tests are included to verify the new behavior. These tests define contracts with valid and invalid unit combinations. The invalid cases must fail the validation step. The valid cases must pass. The tests are designed to fail if the validation logic is removed or broken. This ensures the feature is actively enforced. The host gate runs these tests locally before pushing to CI. CI must remain green for the merge to proceed. Evidence of success includes the test output showing all cases passing and the unified diff showing the new validation logic. The diff applies cleanly with git apply. No secrets are exposed in the code or logs. The implementation is minimal and focused on the specific requirement of dimensional analysis.

<!-- drafted by the CIOS dev queue (job #13899, model tier mid); merged on green CI, reported -->
## Dimensional Analysis Pass in SEAL Compiler

The SEAL compiler introduces a static dimensional analysis pass to enforce unit consistency in paper-only trading logic. This pass operates after type inference and before code generation. It tracks physical dimensions for all variables, such as price, volume, time, and currency. The compiler rejects expressions that mix incompatible dimensions, preventing subtle errors in strategy calculations.

For example, adding a price value to a volume value triggers a compile-time error. The pass supports derived units, allowing valid operations like multiplying price by volume to yield currency. It also handles time-based operations, ensuring that duration calculations remain consistent.

This feature is strictly for paper and testnet environments. It does not interact with mainnet, real wallets, or live trading systems. The implementation uses a simple dimension vector for each type, stored in the compiler's symbol table. The pass runs in linear time relative to the number of expressions.

Tests verify that valid expressions compile successfully while invalid ones fail with clear error messages. The CI pipeline includes these tests to ensure the pass does not introduce regressions. The design prioritizes clarity and safety over performance, as the compiler targets small, embedded kernels.

The pass integrates with the existing SEAL type system, requiring no changes to the frontend parser. It extends the type checker with dimension metadata. This approach keeps the implementation minimal and maintainable. The feature supports the CIOS goal of reliable, verifiable paper trading logic without external dependencies.
