# Generate 2026 Q4 Volatility Regime Repor

<!-- drafted by the CIOS dev queue (job #7120, model tier large); merged on green CI, reported -->
## Generate 2026-Q4 volatility regime report for paper strategies

This section produces an offline historical summary of volatility regimes for paper strategies only. All processing stays within testnet boundaries and uses no mainnet connections, wallets, keys, or live orders. The workflow invokes cios-model through a strict fallback chain of gemini, then groq, then openrouter, then local execution. Regime detection draws on existing kernel modules for ADX thresholds, mean reversion, and multi-objective fitness to classify market states from historical series. Real logic executes inside the target without stubs or comment placeholders. Tests that exercise the full chain must fail before the change and pass after it. Host gate verification plus green CI results supply the required evidence through captured test output and the exact unified diff. The resulting report file records regime counts, transition frequencies, and fitness scores for the 2026-Q4 window while remaining fully reproducible on paper data alone.

<!-- drafted by the CIOS dev queue (job #14176, model tier large); merged on green CI, reported -->
## Generate 2026-Q4 volatility regime report for paper krakenbot

This section outlines the process for producing the 2026-Q4 volatility regime report limited to historical data study. All work remains on paper or testnet. No mainnet access, real wallets, keys, secrets, or live trading commands are permitted at any stage.

The report generation invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Each step validates regime detection logic against stored walk-forward and Monte Carlo datasets before advancing. Real computation occurs inside the target modules rather than stubs or comments.

Tests must demonstrate failure prior to the applied change and pass after it. Host gate checks and full CI runs confirm green status. Evidence consists of captured test output together with the exact unified diff that introduced the functional update.

The resulting document stays between 120 and 300 words, begins with a level-two heading, and uses only plain ASCII punctuation without code fences. All references point exclusively to existing kernel sources such as paper_regime.c, fitness.c, and walkforward.c.
