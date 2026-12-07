# Document Numerics Precision Contract For

<!-- drafted by the CIOS dev queue (job #3048, model tier mid); merged on green CI, reported -->
## Numerics Precision Contract for CIOS Engineering Applications

This section defines required floating point behavior for all engineering modules that perform calculations. It closes the gap left by earlier linear solver work that produced inconsistent results across repeated runs. Double precision is mandatory for fitness scoring, risk correlation checks, Monte Carlo sampling, and paper backtest loops. Relative error must stay below 1e-12 after each reduction step. Absolute error on accumulated sums must not exceed 1e-9. Random sequences rely on 64-bit state only. All intermediate values are cleared before reuse. Results are emitted solely in paper or testnet contexts. Model fallback order follows the established chain to keep numeric output identical regardless of which remote supplies the next token. Validation passes only when both forward and reverse accumulation match within the stated bounds. No live assets or external keys are referenced at any stage.
