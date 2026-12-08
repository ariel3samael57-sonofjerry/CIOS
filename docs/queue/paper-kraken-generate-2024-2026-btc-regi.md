# Paper Kraken Generate 2024 2026 Btc Regi

<!-- drafted by the CIOS dev queue (job #4348, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate 2024-2026 BTC regime summary table

This paper-only history study examines BTC regime patterns from 2024 through 2026 using CIOS kernel components. The work stays within testnet bounds and avoids any mainnet activity, live orders, or external keys. Execution begins with cios-model and applies the fallback sequence of gemini, groq, openrouter, and local inference when needed. Relevant sources include kernel/paper_kraken.c for the paper_kraken_pareto entry point, kernel/paper_regime.c for adx threshold logic, kernel/paper_risk.c for the Kelly variant, and kernel/paper_fitness.c for the fitness structure. Additional support comes from kernel/paper_backtest.c and kernel/paper_evolve_fitness.c. The study produces a compact regime summary table that records regime shifts, risk allocations, and fitness scores. All steps follow additive documentation rules and remain under the t3.micro load guard. Output is limited to verified paper results without redundant calls or external dependencies.
