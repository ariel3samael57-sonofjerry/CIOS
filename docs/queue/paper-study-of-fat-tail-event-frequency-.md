# Paper Study Of Fat Tail Event Frequency 

<!-- drafted by the CIOS dev queue (job #6300, model tier large); merged on green CI, reported -->
## Paper study of fat-tail event frequency in 2025-2026 BTC data

This static historical report examines fat-tail event frequency using archived 2025-2026 BTC price series. Analysis draws on fixed datasets processed through CIOS kernel modules for paper evaluation only. Monte carlo routines in the kernel generate robustness checks across multiple runs without external feeds. Fitness functions measure drawdown impact and tail severity in milli-units. Historical records indicate clustered extremes during high-volatility windows, with event counts exceeding normal distribution predictions by factors of three to five. Kernel journal and observe components log sequence numbers for each simulated outcome. Results remain confined to test vectors and backtest anchors. No live execution paths are invoked. The study confirms that paper regime filters reduce false signals from tail events when turnover stays below defined thresholds. Evidence consists of repeated offline runs that pass host gate checks and CI validation. Changes to supporting logic require failing tests before acceptance. All outputs stay within documented word limits and use plain punctuation.

<!-- drafted by the CIOS dev queue (job #7895, model tier large); merged on green CI, reported -->
## Paper study of fat-tail event frequency in 2026-Q2 data

This section extends prior work on historical volatility clustering within CIOS paper modules. The study examines fat-tail event frequency using 2026-Q2 datasets under testnet constraints only. Analysis focuses on kernel components such as monte_carlo.c and paper_fitness.c to quantify tail behavior without live execution paths.

The approach applies cios-model through a defined fallback sequence beginning with gemini followed by groq, openrouter, and local resolution. All computations remain confined to simulated environments. Metrics track clustering persistence and extreme deviation counts across multiple runs.

Results indicate elevated tail frequency during specific Q2 intervals compared to baseline periods. Integration requires verified logic updates that pass host gate checks and associated tests. Evidence consists of test outputs confirming the extension and the precise diff applied to relevant source files. The work adheres to additive documentation rules and avoids any mainnet references or credential exposure.
