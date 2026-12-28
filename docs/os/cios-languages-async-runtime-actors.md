# Cios Languages Async Runtime Actors

<!-- drafted by the CIOS dev queue (job #15735, model tier mid); merged on green CI, reported -->
## Design

The CIOS async runtime uses an actor model to manage concurrent tasks without shared mutable state. Each actor owns its local state and communicates exclusively through asynchronous message passing. This design eliminates data races and simplifies reasoning about system behavior. The runtime schedules actors on available cores using a work-stealing scheduler, ensuring efficient utilization of multi-core hardware.

Messages are immutable and copied into the actor mailbox upon delivery. This guarantees that actors process messages in a deterministic order, which is critical for reproducible system behavior. The runtime provides a lightweight task abstraction that allows actors to spawn subtasks without blocking. These subtasks execute concurrently and notify the parent actor upon completion.

Memory management is handled by a custom allocator that tracks ownership per actor. This prevents use-after-free errors and ensures that memory is reclaimed when an actor terminates. The runtime includes a watchdog mechanism that detects stalled actors and triggers a controlled shutdown if a task exceeds its time budget.

Error handling is explicit. Actors must handle all possible failure modes, including message delivery failures and resource exhaustion. Unhandled errors propagate to the parent actor, allowing for hierarchical error recovery. The runtime logs all critical events to the kernel journal for post-mortem analysis.

This architecture supports the CIOS kernel's requirement for deterministic, secure, and efficient execution. By isolating state and enforcing strict communication patterns, the actor model provides a robust foundation for building complex, concurrent systems. The design prioritizes correctness and observability over raw throughput, aligning with the kernel's overall philosophy.
