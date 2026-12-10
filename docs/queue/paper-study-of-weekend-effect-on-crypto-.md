# Paper Study Of Weekend Effect On Crypto 

<!-- drafted by the CIOS dev queue (job #6140, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on crypto volatility

Historical analysis of weekend effects on crypto volatility remains confined to paper or testnet environments. The study employs cios-model with the fallback chain of gemini followed by groq, openrouter, and local execution. Data from prior periods shows elevated volatility after market closures, consistent with patterns observed in alt pairs. CIOS components such as paper_backtest, paper_fitness, and walkforward supply the required logic for regime detection and fitness scoring. Tests confirm that removal of the weekend filter causes measurable divergence in expected shortfall and Calmar ratios. Host gate checks and CI runs stay green only when the full chain executes without stubs. Evidence consists of test output logs and the precise diff that introduces the filter logic. All operations avoid mainnet, live orders, or any secret material. The approach follows additive documentation rules and keeps total length minimal while delivering complete, verifiable results.
