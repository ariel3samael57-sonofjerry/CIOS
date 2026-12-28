# Micro Training Teacher Harvest As Capped

<!-- drafted by the CIOS dev queue (job #16634, model tier tiny); merged on green CI, reported -->
## Design

The micro-training teacher harvest operates as a capped micro-job system to prevent resource exhaustion and ensure deterministic execution. The design enforces strict boundaries on job duration, memory allocation, and output size. Each harvest task is isolated in a lightweight container that shares the kernel address space but maintains independent state for the training loop.

The scheduler assigns harvest jobs only when the t3.micro load guard confirms available CPU cycles. This prevents local LLM inference from competing with the evolve process. If a backend times out, the system fails over to the next remote in the chain rather than extending a single call beyond the configured cap. This failover mechanism ensures that transient network issues do not block the entire training pipeline.

Job outcomes are logged with precise metrics including success status, execution time, and token usage. The system tracks success rates by job kind to adjust future scheduling priorities. High-scoring job types receive more frequent allocation, while low-performing types are throttled. This adaptive scheduling optimizes the overall throughput of the micro-training system.

The harvest process generates capped micro-jobs that are small enough to complete within the timeout window. Each job produces a single, verifiable output that can be validated against expected test vectors. The validation step ensures that only correct outputs are accepted into the training dataset. Incorrect outputs are discarded and logged for diagnostic purposes.

Memory management is strict to prevent leaks and fragmentation. The kernel allocates fixed-size buffers for each job, and these buffers are freed immediately upon completion. This deterministic memory usage ensures that the system remains stable even under sustained load. The design prioritizes reliability and predictability over raw performance, ensuring that the micro-training system operates safely within the constraints of the CIOS kernel.
