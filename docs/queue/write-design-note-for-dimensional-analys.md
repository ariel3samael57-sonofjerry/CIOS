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
