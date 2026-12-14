# Engres Gap Report Template For Missing D

<!-- drafted by the CIOS dev queue (job #11043, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for missing dimensional units in contracts

This template guides identification of contracts lacking proper dimensional unit checks via ENGRES. Reports list contract identifiers, expected units, observed mismatches, and verification steps using paper-only methods. Analysis employs cios-model with the specified fallback sequence. Each entry requires evidence from failing tests prior to any modification and confirmation of green CI status after integration. Focus remains on testnet or simulated environments exclusively. Gaps are documented with precise location in kernel sources such as engres.c and related fitness modules. Resolution involves adding real logic for unit validation that causes test failures when absent. Host gate approval follows successful application of changes. Additional fields capture the impact on fitness calculations and regime detection routines. Documentation ensures traceability to the five-line ENGRES implementation for dimensional verification.
