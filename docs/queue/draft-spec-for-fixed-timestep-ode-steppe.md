# Draft Spec For Fixed Timestep Ode Steppe

<!-- drafted by the CIOS dev queue (job #11630, model tier large); merged on green CI, reported -->
## Draft spec for fixed-timestep ODE stepper in SEAL

This section closes a simulation capability gap for research apps in CIOS version 0.99.0. The fixed-timestep ODE stepper integrates into SEAL via kernel/ files that already exist for fitness and evolve logic. All work stays paper or testnet only. No mainnet, real wallets, keys, secrets, or live orders are permitted at any stage.

The stepper must contain real logic in the target file. Stubs, comments only, or scaffolding changes fail acceptance. Tests must fail without the change and pass after it. Host gate plus CI must stay green. Evidence requires both test output and the exact unified diff that applies cleanly with git apply.

The plan uses cios-model with the fallback chain gemini then groq then openrouter then local. Changes remain additive in Drive. Only minimal diffs are emitted. The document stays between 120 and 300 words, uses plain ASCII, and avoids any code fences. Real implementation plus failing tests form the required proof before merge.
