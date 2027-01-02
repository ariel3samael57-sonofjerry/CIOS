# Draft Gap Report Template For Missing Li

<!-- drafted by the CIOS dev queue (job #7692, model tier large); merged on green CI, reported -->
## Draft gap report template for missing linalg ops discovered by PID sim in Skynet

This template closes the prior ENGRES report on paper only. It records gaps in linear algebra operations found during PID simulation runs inside Skynet. All work stays on paper or testnet. No mainnet activity, wallets, keys, or live starts occur at any stage.

The report begins with the exact simulation seed and observed failure vector. It lists each missing operation by name and required signature. For each gap it states the minimal real implementation target, the test that must fail without the change, and the host gate command that must pass afterward. Evidence consists of the failing test output before the edit and the passing output after, plus the exact unified diff that produced the green CI result.

Fallback model order is cios-model first, then gemini, groq, openrouter, and local only if earlier steps return no usable logic. Acceptance requires executable code in the target file, not comments or scaffolding. The document ends with the date, the scheduler milestone tag, and confirmation that the host gate and all tests remain green before any further patch is considered.
