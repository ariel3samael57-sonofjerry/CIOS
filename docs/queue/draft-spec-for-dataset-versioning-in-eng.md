# Draft Spec For Dataset Versioning In Eng

<!-- drafted by the CIOS dev queue (job #15179, model tier large); merged on green CI, reported -->
## Draft spec for dataset versioning in engineering research kit

This section defines tooling for experiment reproducibility in the CIOS engineering research kit. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted at any stage.

The design centers on cios-model with an explicit fallback chain: gemini first, then groq, openrouter, and local execution last. Versioning must capture dataset state, model prompts, random seeds, and fitness metrics so that any run can be recreated exactly. Storage uses existing kernel structures such as ramfs and journal entries to keep changes additive.

Acceptance requires real logic inside the target module rather than stubs or comments. Tests must fail before the change and pass after. Evidence consists of host gate results, CI output showing green status, and the precise diff that produced the outcome. Every addition earns its place by enabling a failing test to succeed without extra cycles or redundant files.

The spec limits scope to minimal viable steps that satisfy the scheduler metrics for test_vectors and related milestones. Changes follow the rule that only verified, green-CI patches are merged. This approach reduces wasted tokens while ensuring traceability across research iterations.
