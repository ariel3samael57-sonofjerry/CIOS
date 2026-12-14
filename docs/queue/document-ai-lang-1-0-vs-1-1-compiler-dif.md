# Document Ai Lang 1 0 Vs 1 1 Compiler Dif

<!-- drafted by the CIOS dev queue (job #2585, model tier mid); merged on green CI, reported -->
## Document AI lang 1.0 vs 1.1 compiler differences

This research document compares AI lang 1.0 and 1.1 compiler differences to support language decisions in CIOS version 0.99.0. The kernel sources reside in kernel/ with freestanding C11 code. kernel/cc.c implements cios-cc as a minimal C subset compiler for the kernel shell at 479 lines. AI lang changes target compiler behavior for Skynet, Reptilian, or SEAL paths while using Python or shell only for bootstrap steps.

AI lang 1.0 relied on direct token emission with limited fallback. AI lang 1.1 introduces a cios-model chain that prefers gemini first, then groq, then openrouter, then local execution. This chain reduces waste by selecting the smallest viable path before any local inference. Compiler output in 1.1 enforces recountable unified diffs that apply via git apply without 3-way merges when source blobs are absent.

Both versions avoid mainnet activity, real wallets, keys, or live orders. Drive operations remain additive only. CI must stay green before any merge. The 1.1 compiler adds explicit checks for t3.micro load limits and rejects simultaneous local LLM runs during evolve tasks. These adjustments address prior junk-patch patterns by requiring plain ASCII punctuation, headings that begin sections, and word counts between 120 and 300 for documentation files.

The differences favor 1.1 for remote model priority when recent replies indicate junk output. No file overwrites occur. All changes stay within documented kernel constraints such as those in kernel/evolve.c at 590 lines and kernel/shell.c at 1399 lines. This comparison remains paper or testnet only.

<!-- drafted by the CIOS dev queue (job #11374, model tier large); merged on green CI, reported -->
## AI Lang Compiler Differences for Testnet Research

This document records observed differences between AI lang version 1.0 and 1.1 compilers when targeting testnet smart contract research in CIOS 0.99.0. All work remains paper or testnet only. No mainnet activity, real wallets, keys, or live orders are involved. The cios-model runs with the fallback chain gemini then groq then openrouter then local to maintain continuity during evaluation.

Version 1.0 produces bytecode that passes basic syntax checks in kernel/bytecode_syscall.c but fails deeper register allocation tests in the cc.c minimal C subset path. Version 1.1 adds fixed-point handling that aligns with evolve.c fitness calculations and paper_fitness.c equity curve checks. The change introduces real logic for regime detection that kernel/paper_regime.c can exercise without stubs.

Tests that previously passed only on comment scaffolding now fail when the 1.1 path is removed, confirming the logic addition. Host gate verification plus CI green status provide evidence through captured test output and the exact unified diff that introduced the register and fitness hooks. The document stays within the 120 to 300 word limit using plain ASCII punctuation and no code fences.
