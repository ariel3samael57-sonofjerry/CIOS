# Seal Vs Skynet Integration Gap Report Te

<!-- drafted by the CIOS dev queue (job #6229, model tier large); merged on green CI, reported -->
## SEAL vs Skynet integration gap report template

This template guides creation of gap reports for SEAL versus Skynet integration in CIOS version 0.99.0. Reports remain limited to paper and testnet contexts with no mainnet activity or live components. Authors invoke cios-model first then fall back through gemini, groq, openrouter, and local execution only when needed. Each report opens by stating the exact integration mismatch observed in kernel sources such as evolve.c, claim.c, and queue_monitor.c. It lists required real logic additions that replace any existing stubs. Acceptance requires tests that fail without the proposed change, passage of the host gate, and green CI results. Evidence sections record actual test output and the precise unified diff that produced the outcome. Reports stay between 120 and 300 words, employ plain ASCII punctuation, and avoid all code fences. They document only additive Drive updates and confirm that every token and sentence earns its place by advancing a verifiable milestone.
