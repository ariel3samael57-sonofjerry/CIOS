## Historical price-impact study for Krakenbot position sizing

This section documents a paper/testnet-only study that analyzes archived CSV data on a t3.micro host and produces a PDF report. The study estimates historical price impact for Krakenbot position sizing. It uses cios-model with the fallback chain gemini, then groq, then openrouter, then local. If a backend times out, the run fails over to the next remote in the chain rather than extending a single call past the configured cap.

The study does not connect to mainnet, does not use real wallets or keys, and does not start live trading. No secrets are stored or emitted. Inputs are archived CSV files; outputs are a PDF report and supporting notes. The report should state assumptions, data range, and limitations, and should keep plain ASCII punctuation without code fences.

The work is additive and documentation-focused. It does not modify kernel sources, weaken tests, or require live orders. The run should remain within the t3.micro load guard and avoid local inference alongside evolve. The report should be reproducible from the archived inputs and should identify any gaps in the CSV data before drawing conclusions about position sizing.
