# Document Dimensional Analysis Rules For 

<!-- drafted by the CIOS dev queue (job #2285, model tier large); merged on green CI, reported -->
## Document dimensional analysis rules for CIOS numerics

Dimensional analysis in CIOS ensures numeric values carry consistent units across kernel modules. All arithmetic on sizes, times, and addresses must preserve base units such as bytes, ticks, or pages. Conversion functions exist only at module boundaries and are required to document the source and target units in comments. 

Kernel code in files such as sched.c, heap.c, and pmm.c performs checks that reject mixed-dimension operations at compile time where possible. Runtime assertions verify that quantities passed to block devices or network stacks match expected dimensions. Paper and testnet builds enforce these checks; no live deployment paths are present.

Rules require explicit casts only when dimensions are proven identical. Implicit promotion between incompatible units is disallowed. Test vectors exercise boundary cases for overflow and underflow while tracking unit integrity. Documentation updates must list every numeric interface and its dimension contract. Changes follow additive review and pass all existing numeric tests before merge.

<!-- drafted by the CIOS dev queue (job #10843, model tier large); merged on green CI, reported -->
## Dimensional Analysis Rules for CIOS Contracts

CIOS contracts require strict dimensional analysis to maintain correctness across fitness, risk, and regime calculations. All operations remain limited to paper or testnet environments with no mainnet activity permitted. Rules enforce checks on equity curves, returns series, and parameter vectors before any evaluation proceeds. Functions such as cios_max_drawdown and paper_fitness_mae_penalty verify length and scale consistency on input arrays. Pareto refinement and objective weighting apply only after confirming matching dimensions between points and weights. Regime detection through adx thresholds and momentum oscillators demands identical series lengths to avoid mismatched comparisons. Walk forward stability tests and monte carlo robustness runs further validate parameter sets against fixed window sizes. Supply verification and fee aware entry routines add boundary checks on expected values. These steps close language capability gaps by requiring real logic in target modules rather than stubs. Host gates and CI must pass with evidence from test output before acceptance. All changes stay additive and follow unified diff format for traceability.
