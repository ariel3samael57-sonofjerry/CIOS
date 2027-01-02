# Write Design Note On Simulation Timestep

<!-- drafted by the CIOS dev queue (job #8549, model tier mid); merged on green CI, reported -->
## Simulation Timestep Control in SEAL

SEAL uses a discrete-event simulation kernel where each timestep advances the global clock by a fixed quantum. The quantum is configured at boot through the kernel command line and cannot change at runtime. All drivers and subsystems register callbacks with the scheduler; each callback receives the current tick count and must complete before the next quantum expires. Long-running work is split across multiple quanta using continuation tokens stored in per-callback state structures.

The scheduler maintains a priority-ordered run queue. High-priority callbacks (interrupt handlers, timer wheels) run first within each quantum. Lower-priority work (filesystem flushes, network retransmits) runs only if time remains. A watchdog counter tracks overruns; if a callback exceeds its budget the scheduler logs the event and defers the remainder to the next quantum.

Deterministic replay requires that the quantum size and callback order are recorded in the simulation manifest. The manifest is written once at startup and hashed into the build artifact. Any change to the quantum or callback registration order produces a different hash, causing CI to fail unless the manifest is regenerated through the approved workflow.

Tests verify that advancing the clock by N quanta produces identical state across runs, that overrun accounting matches the watchdog log, and that the manifest hash matches the committed value. The test suite runs in the freestanding environment without host dependencies.
