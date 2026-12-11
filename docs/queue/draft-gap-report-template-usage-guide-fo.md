# Draft Gap Report Template Usage Guide Fo

<!-- drafted by the CIOS dev queue (job #7517, model tier large); merged on green CI, reported -->
## Draft gap report template usage guide for Drive engineering apps

This template standardizes closure of missing feature reports in Drive engineering apps. All work remains on paper or testnet. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. Select cios-model first, then fall back through gemini, groq, openrouter, and local only when needed.

A valid closure requires real logic placed in the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail without the update and pass after it. Host gate verification plus full CI must both report green before acceptance. Submit test output logs together with the exact diff that produced the result.

The process begins by confirming the gap description matches an open report. Run the chosen model under the fallback chain to generate the minimal change. Verify the diff applies cleanly. Execute the failing test to confirm it now succeeds. Record host gate status and CI outcome as evidence. Only then mark the report closed. This sequence prevents incomplete submissions and maintains consistent quality across all Drive engineering tasks.
