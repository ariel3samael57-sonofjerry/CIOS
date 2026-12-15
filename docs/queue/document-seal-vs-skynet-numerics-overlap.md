# Document Seal Vs Skynet Numerics Overlap

<!-- drafted by the CIOS dev queue (job #11912, model tier large); merged on green CI, reported -->
## SEAL versus Skynet numerics overlap

Kernel numerics reside in evolve.c for fixed point fitness scaled by turnover, paper fitness files for MAE penalties and maximum drawdown, and skynet fp.c for single precision equality. Overlap appears in shared statistical primitives such as momentum oscillators, kelly fractions, and regime detection via ADX thresholds. Paper monte carlo and walk forward modules supply robustness checks that both SEAL additive updates and Skynet callgraph exports can invoke. All routines stay within freestanding C11 limits and operate on synthetic or historical replay data only. SEAL paths emphasize diversity penalties and pareto refinement while Skynet supplies journaled timestamp and event ring structures. Acceptance evidence consists of test output showing failures before the change plus a minimal unified diff that passes host gate and CI. No mainnet paths, keys, or live orders exist in any file.
