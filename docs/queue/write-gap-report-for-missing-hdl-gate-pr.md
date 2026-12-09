# Write Gap Report For Missing Hdl Gate Pr

<!-- drafted by the CIOS dev queue (job #5258, model tier large); merged on green CI, reported -->
## Write gap report for missing HDL gate primitives in Skynet

The gap report identifies absent HDL gate primitives required for Skynet integration in the CIOS kernel. Current sources contain limited gate files such as det3_gate.c and fee_gate.c yet lack complete coverage for HDL synthesis paths in evolve and agent modules. This omission blocks EDA tooling flows that target paper or testnet validation only.

The plan calls for cios-model invocation first with gemini, followed by groq, openrouter, and local fallback. All steps remain confined to test vectors and host gate checks. No production deployment occurs. A change completes only after the host gate passes and tests confirm stability. Prior junk patches indicate that rushed local paths increase failure rates, so mid remote selection is required when prior output quality was low.

The report recommends adding minimal gate stubs in kernel/ to close the synthesis holes while preserving freestanding C11 constraints. Each addition must undergo supply verify and queue monitor before merge. This keeps total word count controlled and ensures the document stays factual without redundant sections.
