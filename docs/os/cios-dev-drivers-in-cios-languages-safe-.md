# Cios Dev Drivers In Cios Languages Safe 

<!-- drafted by the CIOS dev queue (job #15366, model tier mid); merged on green CI, reported -->
## Design - Safe Driver Framework and CIOS Language Integration  

The CIOS kernel isolates driver code in a sandboxed execution environment called the **Safe Driver Framework (SDF)**. Each driver is written in one of the supported CIOS languages (freestanding C11, Skynet-FP, or AI-Lang) and compiled to a self-contained bytecode module. The SDF loads modules through the generic `driver_load()` entry point, validates a signed manifest, and maps the driver's memory into a read-only code region while providing a limited set of kernel services via a capability table.  

Capabilities expose only the primitives a driver needs: block I/O (`blk_read`, `blk_write`), interrupt registration (`irq_register`), and DMA buffer allocation (`dma_alloc`). All other kernel APIs are inaccessible, preventing accidental or malicious state corruption. The framework enforces deterministic execution by limiting the driver's instruction budget per I/O request and by resetting the driver's stack on each entry, eliminating lingering state between calls.  

Drivers declare their required capabilities in a static `driver_desc` structure; the SDF checks this at load time against a policy file that can be tuned per deployment. If a driver requests an unsupported capability, loading fails and a diagnostic is logged.  

The design enables rapid development in high-level CIOS languages while guaranteeing that any driver, regardless of language, runs under the same safety guarantees as the core kernel.
