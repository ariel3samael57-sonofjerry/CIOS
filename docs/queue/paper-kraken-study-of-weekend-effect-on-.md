# Paper Kraken Study Of Weekend Effect On 

<!-- drafted by the CIOS dev queue (job #4354, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of weekend effect on 4h strategies

This section records a paper-only historical analysis of weekend effects on four-hour strategies drawn from Kraken records. All examination stays inside test environments with no mainnet access, real wallets, keys, or live orders. The cios-model runs first, then falls back through gemini, groq, openrouter, and local execution when needed. Historical paper data supplies the inputs for comparing returns, volatility, and drawdowns between weekend and weekday windows. Results remain confined to simulated conditions and support later parameter checks under the same constraints. Procedures follow established CIOS rules that require small, verifiable steps and full documentation before any extension. Output stays factual and repeatable for use in controlled test runs only.

<!-- drafted by the CIOS dev queue (job #6593, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of weekend effect on 4H timeframe BTC volatility

This section records paper-only historical research on weekend effects in 4H BTC volatility using CIOS kernel components. All analysis runs inside the evolve and paper_kraken modules with cios-model under the fallback chain gemini then groq then openrouter then local. No mainnet access, real wallets, keys, or live orders occur at any stage.

The study processes historical series through paper_fitness, paper_risk, and monte_carlo_robustness functions already present in kernel sources. Weekend intervals are isolated by timestamp filters inside paper_regime and walkforward routines. Volatility metrics feed into fitness_calmar and fitness_momentum calculations to quantify any systematic shift. Output remains confined to test vectors and journal logs.

Host gate checks and CI runs confirm the added logic before merge. Evidence consists of failing test output prior to the change and the resulting unified diff that supplies the required weekend filter. The implementation stays within the 0.99.0 kernel tree and respects the t3.micro load guard. All steps follow additive Drive rules and avoid any overwrite of existing files.
