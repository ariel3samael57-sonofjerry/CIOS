# History Study Of Funding Rate Persistenc

<!-- drafted by the CIOS dev queue (job #14352, model tier large); merged on green CI, reported -->
## History study of funding-rate persistence across altcoin pairs

Archival data analysis of funding-rate persistence in altcoin pairs relies on CIOS paper-only modules. The study processes historical return series through walk_forward_expanding in backtest_walkforward.c and batch_walkforward in batch_walkforward.c. These functions expand training windows on static datasets without live feeds or mainnet access.

CIOS invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution when needed. Paper fitness metrics from paper_fitness.c and paper_kraken.c quantify persistence via regime filters and drawdown checks. Monte Carlo stubs in cios_monte_carlo.c and paper_drawdown.c generate synthetic paths for robustness tests only.

All runs stay within testnet boundaries. Kernel components such as evolve.c supply fixed-point fitness scoring, while paper_risk.c and paper_slope_filter.c enforce position sizing limits. Results feed into journal logs via journal.c for later review. No real orders, keys, or external accounts participate. Evidence consists of failing test vectors that pass only after the documented logic change, followed by host gate verification and green CI output.
