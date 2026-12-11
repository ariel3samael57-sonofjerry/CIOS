# History Study Of Funding Rate Regime Shi

<!-- drafted by the CIOS dev queue (job #7446, model tier large); merged on green CI, reported -->
## History study of funding-rate regime shifts on Kraken

Public data analysis of funding-rate regime shifts forms a core paper-only workflow in CIOS 0.99.0. The study ingests historical Kraken perpetual-swap records through the evolve and paper_fitness modules to detect transitions between low-volatility and high-volatility funding states. Fixed-point arithmetic in evolve.c computes multi-objective scores that combine profit factor, maximum drawdown, and regime persistence without any live exchange access.

Kernel components such as monte_carlo.c and walkforward.c supply the statistical backbone. These routines run repeated forward-validation passes on archived tick data to measure stability of detected shifts. Results feed into paper_risk.c for position sizing under each regime, confirming that threshold rules derived from public feeds remain robust across 198 logged job outcomes.

Fallback model selection follows the documented chain of cios-model, gemini, groq, openrouter, and local execution. All paths operate on test vectors only. Host-gate verification and CI checks must pass before any schedule entry advances. The approach records regime dates, transition probabilities, and fitness deltas while preserving strict separation from mainnet activity.
