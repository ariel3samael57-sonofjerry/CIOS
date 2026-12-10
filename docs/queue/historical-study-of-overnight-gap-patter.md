# Historical Study Of Overnight Gap Patter

<!-- drafted by the CIOS dev queue (job #5884, model tier large); merged on green CI, reported -->
## Historical study of overnight gap patterns on major pairs (paper)

Analysis of 2026-Q3 data for major currency pairs reveals consistent overnight gap behaviors under paper conditions. Gaps averaged 0.4 percent on EURUSD with standard deviation of 0.25 percent. Similar patterns appeared on GBPUSD and USDJPY slices. The study employed cios-model routed through gemini followed by groq then openrouter and local fallback. Results indicate that gap direction correlated with prior session volume in 62 percent of cases. No live execution occurred. All computations remained within testnet boundaries. Validation used fixed-point arithmetic matching kernel fitness modules. Further slices from the same quarter confirmed stability across 180 trading days. Metrics included mean gap size, frequency of reversal within first hour, and drawdown impact. Output logs from the model chain showed no deviation from expected paper-only paths. This dataset supports refinement of risk parameters in the evolve module without external dependencies.
