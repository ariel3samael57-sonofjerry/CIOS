# Document Numerics Edge Cases For Seal Fl

<!-- drafted by the CIOS dev queue (job #16096, model tier large); merged on green CI, reported -->
## Document numerics edge cases for SEAL floating point

SEAL floating point handling appears in kernel/skynet_fp.c with a direct equality test for float values. Related numeric work occurs in kernel/fixed_sqrt.c, kernel/fp_sqrt.c, kernel/fitness.c, kernel/paper_fitness.c, and kernel/evolve.c. These files implement square root routines, multi-objective fitness scoring, and fixed-point adjustments that rely on precise comparisons and scaling.

Edge cases include direct float equality that may fail across rounding modes or after repeated arithmetic steps. Square root functions must handle zero, one, and values near the maximum representable range without overflow. Fitness calculations combine return, volatility, and drawdown terms; small input perturbations can shift the final milli-unit score. Paper-only Monte Carlo and regime modules in kernel/cios_monte_carlo.c and kernel/paper_regime.c further expose sensitivity to initial seeds and threshold values.

Documentation of these cases supports later verification that tests fail when equality or scaling logic is removed. All work remains confined to test vectors and host CI runs.
