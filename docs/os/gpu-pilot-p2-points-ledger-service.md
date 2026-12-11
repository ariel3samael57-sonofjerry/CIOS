# Gpu Pilot P2 Points Ledger Service

<!-- drafted by the CIOS dev queue (job #9728, model tier large); merged on green CI, reported -->
## Design

The points ledger service for GPU-PILOT P2 records and validates point allocations across kernel components. It builds on existing structures in kernel/gui.c for ownership modes and kernel/evolve.c for fixed-point fitness calculations. The service maintains a simple ledger using static variables and linked lists similar to those in kernel/heap.c and kernel/memory_manager.c. Entries track point values derived from fitness scores and regime checks found in kernel/paper_regime.c and kernel/fitness.c. Validation occurs through functions that mirror the gate checks in kernel/det3_gate.c and kernel/fee_gate.c. Updates remain additive only, consistent with drive rules, and integrate with the journal in kernel/journal.c for logging. The design avoids mainnet operations and relies on paper-only paths present in multiple fitness and risk modules. All operations stay within freestanding C11 limits used throughout kernel/. This approach ensures the ledger supports pilot phases while passing host gates and CI checks before any merge.
