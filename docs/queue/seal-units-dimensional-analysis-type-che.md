# Seal Units Dimensional Analysis Type Che

<!-- drafted by the CIOS dev queue (job #6640, model tier large); merged on green CI, reported -->
## SEAL: units/dimensional analysis type checker design

SEAL adds a units and dimensional analysis type checker to the CIOS kernel language layer for STEM workloads. The checker operates on freestanding C11 sources in kernel/ and related modules. It validates physical quantities and derived units at compile time using existing callgraph and static analysis hooks. Paper and testnet execution only apply. No mainnet activity, wallets, keys, or live orders are permitted.

The implementation uses cios-model with the fallback sequence gemini, groq, openrouter, then local. Real logic must reside in the target file. Stubs, comments, or scaffolding are rejected. Tests must fail before the change and pass after. Host gate verification plus green CI are required. Evidence consists of test output logs and the exact unified diff that produced the result.

Design integrates with kernel/static_analysis.c and kernel/callgraph.c for symbol tracking. It extends the compiler in kernel/cc.c to emit unit metadata during parsing. Fitness metrics from kernel/paper_fitness.c and kernel/evolve.c weight checker accuracy against turnover. All changes remain additive. Drive files are never overwritten. The checker supports only documented kernel symbols and avoids any external network or storage side effects beyond test vectors.
