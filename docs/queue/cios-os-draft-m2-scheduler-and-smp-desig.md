# Cios Os Draft M2 Scheduler And Smp Desig

<!-- drafted by the CIOS dev queue (job #746, model tier mid); merged on green CI, reported -->
## CIOS OS: Draft M2 Scheduler and SMP Design Spec (Part A: Smaller Slice)

The CIOS OS aims to implement a lightweight scheduler and SMP (Symmetric Multi-Processing) support to enhance its capabilities while keeping the footprint minimal. This draft focuses on a smaller slice of the implementation, ensuring simplicity and ease of integration.

### Scheduler Design

The scheduler will use a round-robin algorithm to manage process execution across available CPU cores. Each process will have an equal time slice, promoting fairness and preventing any single process from monopolizing resources. This approach is straightforward and effective for our needs.

### SMP Support

SMP support will be enabled by detecting multiple CPU cores during boot. Once detected, the scheduler will distribute processes evenly across all cores, maximizing parallel processing power. To achieve this, we will utilize atomic operations and synchronization primitives provided by the C standard library.

### Implementation Strategy

To keep the changes small and manageable, we will:
1. Introduce a new `scheduler.h` header file to encapsulate scheduling logic.
2. Modify the existing `process.c` file to include scheduling functions.
3. Update the `boot.c` file to detect CPU cores and initialize SMP support.

By following this strategy, we can ensure that the scheduler and SMP support are integrated seamlessly into the CIOS OS, enhancing its performance without compromising its simplicity.
