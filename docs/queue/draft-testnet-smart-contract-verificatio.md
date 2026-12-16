# Draft Testnet Smart Contract Verificatio

<!-- drafted by the CIOS dev queue (job #7684, model tier large); merged on green CI, reported -->
## Draft testnet smart-contract verification harness spec

This harness runs exclusively inside a local VM under paper or testnet conditions. It invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution only when prior steps return no usable result. The target contract must contain executable logic that alters observable state; stubs, comments, or scaffolding are rejected at review.

Verification requires two independent tests that fail on the unmodified tree and pass after the change. The host gate executes before any merge and must report green status together with CI output. Evidence consists of the failing test log, the passing test log after the edit, and the exact diff that produced the improvement.

All steps remain additive. No secrets, keys, or live endpoints are referenced. The process records each outcome against the scheduler metrics for kind smart-contract and milestone targets. Only changes that satisfy the gate and produce measurable fitness gains are retained.

<!-- drafted by the CIOS dev queue (job #13969, model tier large); merged on green CI, reported -->
## Draft testnet smart-contract verification checklist

This checklist applies only to testnet or paper runs. No mainnet activity, wallets, keys, or live orders are permitted at any stage. Verification begins with the cios-model using the ordered fallback of gemini, groq, openrouter, and local execution. The target must contain complete functional logic rather than stubs, comments, or scaffolding. Tests are required to fail in the absence of the intended change and must pass after it. Host gate checks and full CI must both report green status before any merge. Evidence consists of captured test output together with the exact unified diff that produced the result. All steps remain additive and respect load limits. Only the smallest set of files needed for the logic change is modified. The process records outcomes to improve future selection of remote paths over local shortcuts when prior attempts produced unusable output.
