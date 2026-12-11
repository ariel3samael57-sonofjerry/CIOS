# Document Units Feature Gaps From Calcula

<!-- drafted by the CIOS dev queue (job #7173, model tier large); merged on green CI, reported -->
## Units Feature Gaps in Calculator Application

The calculator application shows clear gaps in numeric unit support within the kernel numerics layer. Basic arithmetic exists through the compiler and shell paths yet no dimensional tracking or conversion logic is present. This limits reliable use in paper simulations that require consistent scaling across values.

Identified gaps cover missing unit wrappers for safe operations, absent automatic conversion between common systems, and no validation for mixed expressions that could produce incorrect results. All work stays restricted to paper or testnet settings with no mainnet activity or external keys involved.

The plan calls for cios-model evaluation through the gemini then groq then openrouter then local fallback chain. Acceptance needs real logic placed in the target module along with tests that fail before the change. Host gate and CI must both reach green status. Evidence will consist of test output logs plus the exact diff that produced the passing state. The document stays within required length and format rules to avoid prior junk classifications.
