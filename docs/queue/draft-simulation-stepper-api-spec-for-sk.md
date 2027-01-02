# Draft Simulation Stepper Api Spec For Sk

<!-- drafted by the CIOS dev queue (job #2699, model tier large); merged on green CI, reported -->
## Draft simulation stepper API spec for Skynet with event scheduling

This document defines a minimal stepper interface for discrete event scheduling inside the Skynet subsystem of CIOS 0.99.0. The interface supports ordered execution of simulation steps for future physics and EDA engineering workloads on paper or testnet environments only. No mainnet activity, live wallets, keys, or external trading is permitted. The design uses cios-model with the fallback sequence gemini, groq, openrouter, then local execution.

Core operations consist of schedule, advance, and observe. Schedule accepts an event descriptor containing time, priority, and handler reference. Advance advances the global clock to the next pending event and invokes the handler. Observe returns the current clock value and a count of remaining events without side effects. All state resides in kernel structures already present in kernel/evolve.c and kernel/observe.c. The stepper integrates with the existing vfs and proc layers through standard file descriptors.

Event ordering follows strict monotonic time with stable priority tie-breaking. Handlers execute in kernel context and must complete without blocking. Error conditions return through existing errno values. The specification avoids new data structures and reuses the journal and slab allocators. Implementation remains confined to freestanding C11 sources under kernel/. Future extensions for physics models will attach through the same event descriptor without altering the core stepper loop.

<!-- drafted by the CIOS dev queue (job #8557, model tier mid); merged on green CI, reported -->
## Draft simulation stepper API spec for Skynet physics models

The simulation stepper API provides a deterministic, single-threaded interface for advancing physics models in discrete time steps. The API targets HDL/EDA tooling workflows where reproducibility and formal verification matter. All functions operate on opaque context handles allocated by the caller; no global state is used.

The core entry point `sk_step(ctx, dt, inputs, outputs)` advances the model by `dt` nanoseconds. `dt` must be a positive integer multiple of the model base period. `inputs` and `outputs` are typed buffers described by a schema registered at context creation. The function returns a status code: zero on success, negative on schema mismatch, positive on domain violation (for example, NaN propagation or energy non-conservation beyond tolerance).

Context creation `sk_ctx_new(schema, params, &ctx)` validates the schema against a compiled model descriptor and binds parameter values. Parameters are fixed-point Q16.16 values; the schema encodes units and valid ranges. Destruction `sk_ctx_free(ctx)` releases all associated buffers.

A checkpoint facility `sk_checkpoint(ctx, &snap)` serializes the minimal state needed to resume. `sk_restore(ctx, snap)` rewinds to that state. Both operate in O(1) time relative to model size by design.

The API is freestanding C11 with no allocation after context creation. All buffers are caller-owned. A reference implementation exists in `kernel/hdl_exporter.c` and `kernel/evolve_optimizer.c`. Test vectors live in `kernel/test_vectors/` and exercise step accuracy, checkpoint round-trip, and schema rejection paths.
