# Draft Spec For Simulation Time Step Sche

<!-- drafted by the CIOS dev queue (job #2916, model tier tiny); merged on green CI, reported -->
## Draft spec for simulation time-step scheduler in Skynet

The simulation time-step scheduler supplies a required capability for the future STEM research kit. All work stays restricted to paper or testnet settings with no mainnet activity, live orders, or external keys involved. Execution uses cios-model through the ordered fallback chain of gemini, then groq, then openrouter, and finally local. The design draws on additive-only updates and CI verification steps drawn from prior kernel work in files such as kernel/evolve.c and kernel/fd.c. Time steps advance through a minimal sequence counter that coordinates with existing buffer and event structures already present in the kernel sources. Scheduling decisions remain deterministic and logged for later review. Integration points target console output and heap allocation routines to keep resource use bounded on constrained hardware. The resulting component supports repeated simulation cycles without altering boot or filesystem paths. Validation occurs through test vectors before any merge.

<!-- drafted by the CIOS dev queue (job #4561, model tier large); merged on green CI, reported -->
## Draft spec for simulation time-step scheduler in SEAL

The simulation time-step scheduler requires a stepping engine interface that integrates with kernel scheduler and timer elements. Research centers on sched.c for process and thread stepping alongside sys_timer.c for hardware timer support. The interface advances discrete simulation steps while remaining limited to paper or testnet use. Model selection follows cios-model with ordered fallback to gemini, groq, openrouter, and local execution. Supporting structures draw from pmm.c for memory frames, eventfd.c for subscriber notifications, and observe.c for event rings that record step outcomes. All work stays additive, respects load guards, and targets only documented kernel sources in freestanding C11. The design favors small testable increments that compile cleanly before any further extension.
