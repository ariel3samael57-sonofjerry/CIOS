# Seal Specify Dimensional Analysis Annota

<!-- drafted by the CIOS dev queue (job #7782, model tier large); merged on green CI, reported -->
## SEAL: Specify dimensional analysis annotation syntax

SEAL defines a paper-only syntax for dimensional analysis annotations in CIOS kernel contracts. Annotations attach units and scaling factors to variables and function returns using a compact prefix form. Each annotation lists base dimension, exponent, and optional conversion factor separated by colons. The syntax applies only to test vectors and simulated environments.

Implementation requires real logic inside the target file rather than stubs or comments. Tests must fail when the annotation checker is absent. The change proceeds through cios-model with the ordered fallback gemini then groq then openrouter then local. Host gate verification and CI must both report green before merge. Evidence consists of failing test output captured before the edit and the resulting unified diff after the edit.

The syntax remains restricted to paper or testnet use. No mainnet deployment, live orders, or external keys are permitted. Dimensional checks integrate with existing fitness and evolve modules to validate scaling during Monte Carlo runs. Acceptance occurs only after the host gate confirms both the new tests pass and the prior failures are resolved by the annotation logic.
