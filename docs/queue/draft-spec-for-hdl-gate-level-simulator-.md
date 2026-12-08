# Draft Spec For Hdl Gate Level Simulator 

<!-- drafted by the CIOS dev queue (job #4117, model tier large); merged on green CI, reported -->
## Draft spec for HDL gate-level simulator stub in AI lang (ENGRES)

This section defines a minimal stub for gate-level HDL simulation inside the CIOS kernel research path. The stub targets hardware interfacing experiments on paper or testnet only. It runs under cios-model with ordered fallback to gemini, groq, openrouter, and local execution when needed. All operations remain offline from live networks and exclude any wallet or key material.

The simulator models basic logic gates and sequential elements drawn from existing kernel drivers such as those in kernel/virtio_blk.c, kernel/nvme.c, and kernel/ahci.c. It accepts netlist descriptions limited to combinational and clocked blocks. Output consists of cycle-accurate state vectors that feed into kernel test vectors without altering source files.

Implementation stays additive. New files appear only under docs/queue/ or kernel/ when the scheduler assigns a test_vectors milestone. Each generated artifact must pass the 100-450 word length rule, use plain ASCII, and begin with a level-two heading. No code fences or expanded prose appear in the final document.

The stub supports verification of portable allocators in kernel/pmm_portable.c and interrupt paths in kernel/idt.c by supplying deterministic gate responses. Integration occurs through the existing claim and evolve mechanisms. All runs log outcomes to the scheduler for scoring against the recorded 0.57 success rate for test_vectors jobs.
