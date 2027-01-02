# Micro Training Per Skill Lora Ties Dare 

<!-- drafted by the CIOS dev queue (job #16632, model tier mid); merged on green CI, reported -->
## Design

The micro-training subsystem implements per-skill LoRA adapters that are merged using TIES (Trim, Elect, Sign) and DARE (Drop And REscale) strategies. Each skill corresponds to a distinct capability domain such as filesystem operations, network stack tuning, or scheduler heuristics. Training runs in isolated worker contexts with fixed memory quotas enforced by the kernel heap allocator. LoRA ranks are capped at 16 with alpha scaling of 32 to bound parameter growth.

TIES merging operates in three phases: trim removes near-zero weights below a configurable threshold, elect selects the dominant sign per parameter across adapters, and sign applies the consensus sign to the merged result. DARE applies structured dropout during merge by randomly zeroing adapter weights before rescaling surviving weights to preserve expected magnitude. Both merge algorithms execute in the kernel's evolve worker pool without allocating additional heap pages.

Merge checkpoints are written to the AIFS journal with CRC32 integrity tags. Rollback restores the previous adapter set by replaying journal entries in reverse order. The merge scheduler prioritizes skills with highest validation loss reduction per training step. Validation uses a held-out trace buffer captured from production workloads.

Concurrency control uses a sequence-locked adapter registry. Readers access the current merged adapter without blocking. Writers acquire exclusive access during merge commit. The registry tracks per-skill metadata including rank, alpha, training steps, and last merge timestamp. All operations are deterministic given identical input traces and seed values.
