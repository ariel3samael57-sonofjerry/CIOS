# Draft Simulation Stepper Api Spec For Sk

<!-- drafted by the CIOS dev queue (job #2699, model tier large); merged on green CI, reported -->
## Draft simulation stepper API spec for Skynet with event scheduling

This document defines a minimal stepper interface for discrete event scheduling inside the Skynet subsystem of CIOS 0.99.0. The interface supports ordered execution of simulation steps for future physics and EDA engineering workloads on paper or testnet environments only. No mainnet activity, live wallets, keys, or external trading is permitted. The design uses cios-model with the fallback sequence gemini, groq, openrouter, then local execution.

Core operations consist of schedule, advance, and observe. Schedule accepts an event descriptor containing time, priority, and handler reference. Advance advances the global clock to the next pending event and invokes the handler. Observe returns the current clock value and a count of remaining events without side effects. All state resides in kernel structures already present in kernel/evolve.c and kernel/observe.c. The stepper integrates with the existing vfs and proc layers through standard file descriptors.

Event ordering follows strict monotonic time with stable priority tie-breaking. Handlers execute in kernel context and must complete without blocking. Error conditions return through existing errno values. The specification avoids new data structures and reuses the journal and slab allocators. Implementation remains confined to freestanding C11 sources under kernel/. Future extensions for physics models will attach through the same event descriptor without altering the core stepper loop.
