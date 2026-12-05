# Draft Units Dimensional Analysis Spec Fo

<!-- drafted by the CIOS dev queue (job #1717, model tier tiny); merged on green CI, reported -->
## Draft units/dimensional analysis spec for SEAL numeric types

This section outlines a paper design for adding units and dimensional analysis to SEAL numeric types inside the CIOS kernel. The feature targets an engineering calculator language extension that operates only on test vectors and simulated workloads. SEAL numeric values would carry an attached dimension tag drawn from a fixed set of base units such as length, mass, time, and current. Arithmetic operations would check dimensional compatibility at evaluation time and reject mismatched expressions before any result is produced.

The design keeps the implementation inside existing kernel structures already present in files such as kernel/learn.c and kernel/evolve.c. No new device drivers or network stacks are required. Dimension tables remain small and are stored in read-only kernel memory after boot. Conversion between compatible units occurs through simple scalar multiplication factors that are also held in static tables. Error paths return a distinct invalid-dimension status rather than numeric results.

All processing stays within the freestanding C11 environment used by the rest of the kernel. The feature is intended for offline calculator sessions only and never interacts with external networks or persistent storage beyond the journal already provided by kernel/journal.c. Future test vectors can exercise the dimension checker without altering scheduler behavior or heap layout. The approach favors minimal added code paths and reuses the existing expression evaluator.
