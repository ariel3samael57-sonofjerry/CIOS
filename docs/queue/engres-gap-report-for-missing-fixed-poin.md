# Engres Gap Report For Missing Fixed Poin

<!-- drafted by the CIOS dev queue (job #9736, model tier large); merged on green CI, reported -->
## ENGRES: Gap report for missing fixed-point arithmetic in Skynet numerics

Skynet numerics rely on double-precision floating point in multiple kernel modules. evolve.c, fitness.c, fitness_calmar.c, fitness_drawdown.c, fitness_momentum.c, cios_monte_carlo.c, paper_fitness.c and related files perform scaling, drawdown and regime calculations with doubles. These paths execute in a freestanding C11 environment that lacks guaranteed FPU behavior across all supported arches.

kernel/skynet_fp.c supplies only an equality helper. No addition, multiplication, division or comparison primitives exist for fixed-point values. As a result, fitness scoring, Monte-Carlo runs and walk-forward logic cannot be made deterministic without external floating-point hardware or emulation.

The absence produces non-reproducible results under varying compiler flags and prevents safe use inside interrupt or early-boot contexts. Existing test vectors pass only because they tolerate floating-point variance; stricter fixed-point tests would fail immediately. Replacing the double usage with a consistent fixed-point representation would close the gap while preserving the documented paper-only constraint.
