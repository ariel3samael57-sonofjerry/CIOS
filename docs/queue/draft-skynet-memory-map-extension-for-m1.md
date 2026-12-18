# Draft Skynet Memory Map Extension For M1

<!-- drafted by the CIOS dev queue (job #5793, model tier large); merged on green CI, reported -->
## Draft Skynet memory map extension for M1

This section outlines a measured extension to the Skynet memory map that builds on the portable physical frame allocator already present in kernel/pmm_portable.c. The work targets M1 milestone requirements while remaining strictly within paper and testnet boundaries. All planning uses the cios-model with the specified fallback order of gemini, groq, openrouter, and local only when remote options are unavailable.

The extension adds support for additional frame tracking structures without altering existing allocation paths in kernel/pmm.c or kernel/memory_manager.c. Changes remain additive and confined to new helper routines that can be validated through existing test vectors. No live deployment steps or external network actions are included.

Roadmap sequencing places this task after completion of current scheduler and journal updates. Validation occurs via the documented test_vectors success rate and the M1 score of 0.22. The plan avoids any modification to boot or console paths and keeps all activity within the freestanding C11 sources under kernel/. Progress is tracked through incremental unified diffs that apply cleanly against the current tree.
