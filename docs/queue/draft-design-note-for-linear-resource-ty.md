# Draft Design Note For Linear Resource Ty

<!-- drafted by the CIOS dev queue (job #2766, model tier large); merged on green CI, reported -->
## Draft design note for linear resource types in future CIOS contracts

Linear resource types assign each kernel object a unique linear identifier that tracks ownership and prevents duplication across subsystems. The approach builds on existing structures in kernel/claim.c and kernel/slab.c by extending the run_one function and kmem_cache layout to record linear handles instead of raw pointers. Research focuses on paper evaluation of allocation sequences that remain valid under simulated scheduler loads from kernel/sched.c. 

Key considerations include integration with the buffer cache in kernel/bcache.c and the virtual memory manager in kernel/vmm.c to ensure handles survive page migrations without extra copies. Fallback model selection follows the prescribed chain of gemini, groq, openrouter, then local inference only when remote endpoints are unavailable. All analysis stays within testnet constraints and avoids any live deployment paths. 

The design records ownership transfer counts and validates them against observed job outcomes logged in the scheduler metrics. This yields a compact representation suitable for future contract verification layers while preserving the freestanding C11 constraints of the kernel sources. Further study will examine interaction with the eventfd ring in kernel/eventfd.c and the journal in kernel/journal.c to confirm linear handles do not increase contention under multi-subscriber workloads.
