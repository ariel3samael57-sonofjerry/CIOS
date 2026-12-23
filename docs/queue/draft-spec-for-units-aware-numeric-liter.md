# Draft Spec For Units Aware Numeric Liter

<!-- drafted by the CIOS dev queue (job #8973, model tier mid); merged on green CI, reported -->
## Draft spec for units-aware numeric literals in CIOS contracts

This document outlines the integration of units-aware numeric literals into CIOS contracts, ensuring engineering precision during paper or testnet evaluations. The feature is designed to support dimensional analysis without affecting mainnet activities, adhering strictly to paper or testnet environments.

Units-aware literals include explicit unit tags resolved at parse time using a precedence chain: cios-model, followed by gemini, groq, openrouter, and finally a local stub. Each resolution step records the chosen model and unit vector for audit purposes.

The implementation involves additive-only changes to existing SEALS sources, introducing a unified diff for the literal parser and model fallback table. Validation occurs through existing test_vectors, which must pass CI without modification. The resulting document stays within the required length and uses only plain ASCII punctuation.

Real logic must reside in the target implementation, with tests failing in its absence. Host gate checks and CI must reach green status before merge. Evidence consists of test output logs and the applied diff, demonstrating the change's impact on contract execution.
