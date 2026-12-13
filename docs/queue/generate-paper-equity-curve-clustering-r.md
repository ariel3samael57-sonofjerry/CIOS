# Generate Paper Equity Curve Clustering R

<!-- drafted by the CIOS dev queue (job #9675, model tier large); merged on green CI, reported -->
## Generate paper equity-curve clustering report for 50 candidates

This section documents paper-only generation of equity-curve clustering reports for 50 candidates. All steps remain restricted to testnet or simulated data with no mainnet access, real wallets, keys, or live orders permitted. The workflow invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution to produce the report.

The process begins by loading candidate equity curves from kernel sources such as paper_fitness.c and evolve.c. Clustering logic applies fixed-point fitness calculations and regime filters drawn from walkforward.c and paper_regime.c. Output consists of grouped curves with stability metrics that satisfy host gate checks and CI green status.

Real implementation logic must reside in the target file. Tests must demonstrate failure before the change and pass after. Evidence requires both test output logs and the exact unified diff. The document stays within 120-300 words using plain ASCII punctuation and avoids any code fences or redundant statements.
