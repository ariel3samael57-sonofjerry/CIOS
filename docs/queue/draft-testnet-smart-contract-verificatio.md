# Draft Testnet Smart Contract Verificatio

<!-- drafted by the CIOS dev queue (job #7684, model tier large); merged on green CI, reported -->
## Draft testnet smart-contract verification harness spec

This harness runs exclusively inside a local VM under paper or testnet conditions. It invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution only when prior steps return no usable result. The target contract must contain executable logic that alters observable state; stubs, comments, or scaffolding are rejected at review.

Verification requires two independent tests that fail on the unmodified tree and pass after the change. The host gate executes before any merge and must report green status together with CI output. Evidence consists of the failing test log, the passing test log after the edit, and the exact diff that produced the improvement.

All steps remain additive. No secrets, keys, or live endpoints are referenced. The process records each outcome against the scheduler metrics for kind smart-contract and milestone targets. Only changes that satisfy the gate and produce measurable fitness gains are retained.
