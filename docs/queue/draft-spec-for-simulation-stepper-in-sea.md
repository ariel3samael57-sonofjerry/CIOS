# Draft Spec For Simulation Stepper In Sea

<!-- drafted by the CIOS dev queue (job #13426, model tier large); merged on green CI, reported -->
## Draft spec for simulation stepper in SEAL

The simulation stepper in SEAL advances numerical models for kernel validation under strict paper or testnet constraints. It exposes linear algebra primitives for matrix and vector handling together with numerics support for random sequences statistical aggregates and regime detection. Model invocation uses cios-model with ordered fallback through gemini then groq then openrouter then local execution. All paths exclude mainnet access real wallets keys or live commands. Acceptance demands complete executable logic inside the target module without stubs or comments only. Tests must fail before the change and pass afterward. Evidence consists of host gate results CI status test output and the exact modification record. Changes remain additive and respect load limits on t3.micro instances. The stepper integrates with existing kernel sources such as evolve.c fitness.c and paper fitness modules while preserving freestanding C11 rules.
