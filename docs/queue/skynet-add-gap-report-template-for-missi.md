# Skynet Add Gap Report Template For Missi

<!-- drafted by the CIOS dev queue (job #10142, model tier large); merged on green CI, reported -->
## Skynet: Add gap report template for missing simulation primitives

This section introduces a gap report template that identifies absent simulation primitives required by engineering applications. The template operates under paper or testnet constraints only and excludes any mainnet activity, real wallets, keys, secrets, or live starts. It directs use of cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution.

The report format requires real logic placed directly in the target file. No stubs, comment-only sections, or scaffolding changes are permitted. Tests must fail in the absence of the update and pass once the change is applied. Evidence consists of host gate results, CI status, test output logs, and the exact diff that produced the outcome.

The template lists each missing primitive, states the required behavior, records the model chain used, and notes the verification steps. It enforces additive updates only and demands that every addition earns its place through measurable test coverage. Mid-remote paths receive preference over local shortcuts when prior attempts produced incomplete results. The resulting document stays within defined length limits and uses only plain punctuation.
