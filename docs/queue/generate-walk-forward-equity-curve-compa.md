# Generate Walk Forward Equity Curve Compa

<!-- drafted by the CIOS dev queue (job #2832, model tier large); merged on green CI, reported -->
## Generate walk-forward equity curve comparison report for top paper strategies

The report produces an automated PDF that compares equity curves from the top paper strategies. It runs exclusively through the existing harness in paper_backtest.c, paper_evolve_fitness.c, paper_fitness.c, paper_risk.c, walkforward_anchor.c, and monte_carlo.c. All execution stays on paper or testnet data. No mainnet access, live orders, real wallets, or keys are used at any stage.

The workflow invokes cios-model first, then falls back through gemini, groq, openrouter, and local only if needed. Output remains limited to the PDF artifact. The process follows additive-only changes and requires green CI before any merge. Every token and step earns its place by reusing the current paper modules without new files or redundant calls. The resulting document stays factual, uses plain ASCII punctuation, and avoids any code fences or secrets.
