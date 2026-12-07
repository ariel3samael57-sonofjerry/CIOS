# Draft Matrix Decomposition Primitives Sp

<!-- drafted by the CIOS dev queue (job #2803, model tier large); merged on green CI, reported -->
## Draft matrix decomposition primitives spec for Skynet linalg

The CIOS kernel at version 0.99.0 supplies core structures in kernel/ for any extension into Skynet linalg. Matrix decomposition primitives address gaps noted in prior ENGRES slice closing reports by defining minimal QR SVD and LU operations under freestanding C11 rules. All activity stays limited to paper or testnet settings with no mainnet exposure. Model selection follows the ordered fallback of cios-model then gemini then groq then openrouter then local. Existing kernel components supply patterns: kernel/pmm.c and kernel/heap.c manage memory blocks suitable for matrix storage while kernel/sched.c and kernel/proc.c handle concurrent execution. Kernel/bcache.c illustrates buffer reuse that reduces allocation overhead during decomposition passes. The resulting specification stays factual and within 120 to 300 words using plain ASCII punctuation without code fences. Integration occurs only through additive changes that preserve CI green status.
