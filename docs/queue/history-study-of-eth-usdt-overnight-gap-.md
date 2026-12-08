# History Study Of Eth Usdt Overnight Gap 

<!-- drafted by the CIOS dev queue (job #3840, model tier large); merged on green CI, reported -->
## History study of ETH/USDT overnight gap patterns 2025-2026

This paper-only study examines historical overnight gap behavior in ETH/USDT pairs across 2025 and 2026 using simulated datasets. Analysis focuses on gap size distribution, frequency of positive versus negative closes, and correlation with prior-day volume. All work remains within test environments and employs cios-model via the specified fallback sequence of gemini, groq, openrouter, and local execution when needed. 

Data slices are drawn from public historical records and processed through kernel components such as paper_backtest and paper_fitness for regime classification. Observed patterns include larger average gaps during low-liquidity windows and clustering around scheduled events. Metrics track mean reversion speed and maximum adverse excursion without any live execution paths. 

Results feed into evolve and monte_carlo modules to generate robustness scores under varied volatility assumptions. Output remains strictly additive to the queue directory and avoids any reference to production keys or mainnet activity. The study records gap statistics at daily resolution and compares them against baseline mean-reversion models for 2025-2026 intervals.
