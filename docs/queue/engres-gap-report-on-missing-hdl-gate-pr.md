# Engres Gap Report On Missing Hdl Gate Pr

<!-- drafted by the CIOS dev queue (job #9347, model tier large); merged on green CI, reported -->
## ENGRES: Gap report on missing HDL gate primitives from circuit app

ENGRES requires real HDL gate primitives for circuit app integration in the CIOS kernel. Current sources show only a five-line dimensional check in engres.c plus minimal stubs in det3_gate.c and fee_gate.c. These lack functional logic for gate evaluation, timing, or synthesis. No host gate tests exist that would fail without the primitives. Paper-only constraints apply throughout, with no mainnet, wallets, keys, or live execution permitted. The plan uses cios-model under the fallback chain gemini then groq then openrouter then local to generate the required logic. Acceptance needs complete gate functions in the target file, tests that fail on the prior state, and green CI after host gate verification. Evidence must include test output plus the applied diff. Mid-remote model paths are required to avoid junk-patch patterns observed in the ledger. This closes the identified gap while respecting all recorded development constraints.
