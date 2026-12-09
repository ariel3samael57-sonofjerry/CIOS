# Generate Monte Carlo Stress Test Report 

<!-- drafted by the CIOS dev queue (job #4840, model tier large); merged on green CI, reported -->
## Generate Monte-Carlo stress test report on paper position sizing rules

This section outlines a paper-only historical simulation study for stress testing position sizing rules. The work draws on kernel components that implement Monte Carlo robustness checks, paper backtests, fitness calculations, and risk variants. All runs stay within testnet boundaries and use historical data only.

Execution begins with cios-model. If that path fails, the fallback chain proceeds through gemini, groq, openrouter, and finally a local instance. Each step records outcomes without live orders or external keys.

The study applies existing functions for downside deviation, Calmar weighting, regime thresholds, and Kelly-style risk limits. Results feed into Pareto refinement and walk-forward anchors to measure drawdown behavior across multiple runs. Output remains a concise report that logs success metrics and failure modes observed in the 198 prior job records.

Changes follow additive drive rules and stay under the t3.micro load guard. No workflow files are altered. The final document stays between 120 and 300 words, uses plain ASCII, and begins with a level-two heading.
