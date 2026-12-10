# Draft Engineering Gap Report Template Fo

<!-- drafted by the CIOS dev queue (job #6704, model tier large); merged on green CI, reported -->
## Draft Engineering Gap Report Template for CIOS Apps

This template guides filing of engineering gaps identified in CIOS applications. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted at any stage.

Reports begin with a clear gap description drawn from application behavior. The chosen model follows the cios-model chain with ordered fallbacks to gemini, groq, openrouter, and local execution. Each submission must demonstrate real logic added to the target component. Stubs, comment-only changes, or scaffolding are not accepted.

Validation requires tests that fail before the modification and pass afterward. Host gate checks plus full CI must reach green status. Supporting evidence consists of captured test output together with the exact diff that produced the result.

The template structure records the originating application, the precise gap, the model path used, the acceptance evidence, and the final status. Reports stay concise, factual, and limited to observable outcomes. This approach ensures gaps are tracked and resolved through verifiable steps only.
