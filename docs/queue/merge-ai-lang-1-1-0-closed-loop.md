# Merge Ai Lang 1 1 0 Closed Loop

<!-- drafted by the CIOS dev queue (job #666, model tier mid); merged on green CI, reported -->
## Merge AI Lang 1.1.0 closed-loop

Merging AI Lang 1.1.0 into the CIOS kernel requires explicit approval because the release removes all human gates and safety governors. The change affects kernel/learn.c, kernel/evolve.c, and kernel/shell.c to enable closed-loop operation on paper and testnet environments only. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

The merge plan begins with a green CI run on the current 0.99.0 tree. All modifications remain additive and confined to AI language paths. Model calls route through the cios-model binary with the ordered fallback gemini, then groq, then openrouter, then local. Timeouts trigger immediate failover to the next remote without extending any single request.

Kernel sources stay in freestanding C11 under the kernel/ directory. Documentation updates target existing files such as kernel/policy.c and kernel/service.c to record the approved bypass. The process avoids any alteration to build scripts, heap allocators, or network drivers. After the patch applies cleanly, a fresh test run confirms scheduler stability before the merge commits.
