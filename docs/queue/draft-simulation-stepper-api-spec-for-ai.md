# Draft Simulation Stepper Api Spec For Ai

<!-- drafted by the CIOS dev queue (job #7423, model tier large); merged on green CI, reported -->
## Draft simulation-stepper API spec for AI lang numerics

This engineering research document names the required features for a simulation stepper API supporting AI language numerics. All work stays limited to paper and testnet settings with no mainnet activity, real wallets, keys, secrets, or live orders allowed. The design uses cios-model with the fallback sequence gemini then groq then openrouter then local. Acceptance criteria demand real logic placed inside the target file, tests that fail without the change, and passage through host gate plus CI with green results. Evidence consists of test output together with the applied diff. The stepper must supply deterministic step execution, fixed-point state updates, and hooks for Monte Carlo sampling drawn from existing kernel modules. Integration points include evolve fitness calculations and paper regime checks. Changes remain additive only and respect load limits on the target hardware. The specification avoids any scaffolding or comment-only placeholders.
