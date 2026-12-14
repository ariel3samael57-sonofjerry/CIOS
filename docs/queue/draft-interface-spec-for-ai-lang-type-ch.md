# Draft Interface Spec For Ai Lang Type Ch

<!-- drafted by the CIOS dev queue (job #2456, model tier tiny); merged on green CI, reported -->
## Draft interface spec for AI lang type-checker with units extension

This research document describes a planned interface for type checking within the AI language, extended to support units of measurement. The checker performs static validation of expressions while propagating dimensional information to detect mismatches such as length added to time. Core operations include inference of base types, attachment of unit annotations, and reporting of conflicts at call sites. The interface exposes entry points for context initialization, expression submission, and result retrieval, all designed for freestanding kernel use. 

Fallback selection begins with the cios-model, then proceeds through gemini, groq, openrouter, and local execution only when prior stages are unavailable. Every step records outcomes without altering persistent storage. The design follows additive-only updates and avoids any live deployment paths. Word counts and punctuation remain plain to ensure direct application of review processes. Total scope stays within documented kernel limits for heap and stack usage.

<!-- drafted by the CIOS dev queue (job #10336, model tier large); merged on green CI, reported -->
## Draft interface spec for AI lang type-checker with SEAL interop

This language research document outlines a draft interface for an AI lang type-checker that supports SEAL interop in the CIOS kernel environment. All work remains restricted to paper or testnet contexts with no mainnet activity, real wallets, keys, secrets, or live operations permitted. The implementation relies on the cios-model primary path with an explicit fallback sequence of gemini, then groq, then openrouter, and finally local execution.

The specification requires concrete logic inside the target module rather than stubs or comment placeholders. Tests must demonstrate failure in the absence of the intended change, followed by passage after the update. Validation occurs through host gate review and full CI execution that reports green status. Supporting evidence consists of captured test output together with the precise diff that produced the observed result.

The interface defines entry points for type validation, interop calls to SEAL structures, and error reporting that integrates with existing kernel journal and proc facilities. All functions operate on freestanding C11 data without external dependencies beyond the listed model chain. Development follows additive changes only, with unified diffs sized for direct application and verified against the t3.micro load constraints.
