# Draft Spec For Simulation Stepper Primit

<!-- drafted by the CIOS dev queue (job #3030, model tier large); merged on green CI, reported -->
## Draft spec for simulation stepper primitive in AI lang

The simulation stepper primitive supplies a minimal time advancement mechanism for AI language runtimes. It supports iterative state updates required by future ODE solvers and HDL style engineering workloads. All activity remains restricted to paper or testnet environments. No mainnet access, real wallets, keys, secrets, or live trading sessions are allowed at any point.

The primitive is invoked through cios-model with an explicit fallback sequence of gemini, groq, openrouter, and local execution. Changes follow additive drive rules and require green CI results before any merge. Unified diffs are the sole format accepted for modifications so that git apply succeeds without three-way merges on missing blobs.

Integration targets existing kernel facilities for memory tracking, scheduling, and console output. Validation occurs via test vectors and milestone checks rather than broad documentation updates. The design avoids redundant calls and keeps token usage minimal by emitting only necessary plain text descriptions.
