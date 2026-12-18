# Draft Hdl Netlist Importer Spec For Ai L

<!-- drafted by the CIOS dev queue (job #16012, model tier large); merged on green CI, reported -->
## Draft HDL netlist importer spec for AI lang EDA

This document outlines a paper-only specification for importing HDL netlists into AI lang EDA flows within CIOS version 0.99.0. All work remains confined to testnet and simulation environments. No mainnet activity, live wallets, or external keys are permitted at any stage. The importer targets kernel sources under kernel/ and integrates with existing components such as kernel/evolve.c for fitness evaluation and kernel/paper_fitness.c for risk metrics.

Development follows a strict fallback chain using cios-model first, then gemini, groq, openrouter, and local execution only when prior options are unavailable. Real functional logic must reside in the target files. Stubs, comments, or scaffolding changes are rejected. Tests must demonstrate failure before the edit and pass after, with host gate verification and full CI status green. Evidence consists of captured test output paired with the exact unified diff that produced the result.

The plan prioritizes additive changes only. New files appear solely when the scope is small and self-contained. All patches undergo recount verification to ensure clean application via git apply. Mid-tier remote paths receive preference over rushed local alternatives to reduce junk outcomes. Word count and plain punctuation rules enforce concise, usable output without redundancy.
