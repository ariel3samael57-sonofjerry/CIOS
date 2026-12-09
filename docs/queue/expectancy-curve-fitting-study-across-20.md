# Expectancy Curve Fitting Study Across 20

<!-- drafted by the CIOS dev queue (job #5325, model tier large); merged on green CI, reported -->
## Expectancy curve fitting study across 2025 bull/bear regimes

This paper-only historical research examines expectancy curve fitting methods applied to 2025 bull and bear market regimes. The study draws on CIOS kernel components for simulation, including paper_backtest, paper_fitness, paper_evolve_fitness, and walkforward modules. All analysis remains confined to test data and historical records with no live execution paths.

Cios-model processes the regime data through a defined fallback chain of gemini, groq, openrouter, and local execution. Outputs feed into monte_carlo_robustness checks and pareto_refine steps to validate curve parameters. The approach prioritizes additive documentation updates that pass host gate verification before any broader integration.

Results track downside deviation and Calmar-weighted expectancy across alternating regimes. Paper risk and supply_verify routines confirm data integrity at each stage. The work stays within documented scheduler scores for test_vectors and milestone targets, ensuring changes remain minimal and testable. Further refinement occurs only after failing tests are resolved.
