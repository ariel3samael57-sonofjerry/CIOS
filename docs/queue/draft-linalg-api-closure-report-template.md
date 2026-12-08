# Draft Linalg Api Closure Report Template

<!-- drafted by the CIOS dev queue (job #4519, model tier large); merged on green CI, reported -->
## Draft linalg API closure report template for engineering apps

This section defines the gap report format required for all ENGRES linear algebra work in CIOS. Reports begin with a clear statement of the target API surface and list missing functions, data types, and test coverage. Each gap receives a priority value based on kernel integration needs and measured impact on existing drivers. Authors record the model chain used, starting with cios-model and falling back through gemini, groq, openrouter, and local execution when needed. All entries remain limited to paper or testnet environments. No references to mainnet activity, live wallets, or external keys appear. Reports close with a short verification checklist confirming that changes stay small, remain locally committed, and pass basic build tests before any later milestone date. Word counts stay between 120 and 300 to keep documents concise and reviewable.
