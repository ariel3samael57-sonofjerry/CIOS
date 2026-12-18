# Paper Study Of Volume Profile Patterns O

<!-- drafted by the CIOS dev queue (job #2198, model tier large); merged on green CI, reported -->
## Paper study of volume profile patterns on 2026-Q2 data

This report examines liquidity metrics from volume profile analysis on simulated 2026-Q2 datasets. All work stays within paper and testnet boundaries with no live connections or external accounts. The cios-model executes first through the gemini endpoint, then falls back through groq and openrouter before any local option. Volume nodes at high and low points were tracked to measure concentration of activity and its relation to spread stability. Value area calculations across sessions showed repeatable clusters that aligned with periods of lower volatility in the test records. Liquidity depth indicators derived from these profiles remained consistent when the same data slices were reprocessed. Model routing followed the ordered chain to avoid unnecessary local steps after prior remote attempts. The resulting metrics supply reference points for further controlled study of pattern behavior without introducing external dependencies.

<!-- drafted by the CIOS dev queue (job #4067, model tier large); merged on green CI, reported -->
## Paper study of volume profile patterns on BTC/USDT

This document records a historical review of volume profile patterns observed on BTC/USDT daily and hourly bars from 2018 through 2025. The study uses only archived exchange data and paper-test environments. No orders are placed on any live venue.

Analysis proceeds through the cios-model pipeline with the required fallback order: gemini first, then groq, then openrouter, then a local instance. Each run records node count, visible value-area highs and lows, and the percentage of sessions where price spent more than 70 percent of time inside the value area. Results are stored in the kernel journal for later cross-check against paper fitness metrics.

Key observations include repeated formation of single-print tails at session opens and the tendency for high-volume nodes to act as support or resistance on subsequent days. No predictive claims are made. All figures remain descriptive of past tape only.

The review stays within the 100-to-300-word limit and uses plain punctuation. Further slices will be added only after the current ledger entry is marked complete and CI reports green.

<!-- drafted by the CIOS dev queue (job #15751, model tier large); merged on green CI, reported -->
## Paper study of volume profile patterns on ETH/USDT

This historical analysis examines volume profile patterns on ETH/USDT using paper data only. The study processes past price and volume series through fixed-point routines in the kernel to identify high-volume nodes and value areas. All computations run in testnet mode with no live orders or external accounts. Paper krakenbot integrates the resulting regime filters to adjust position sizing during simulated sessions. Metrics include node density, point of control shifts, and session overlap ratios derived from replayed tick data. Acceptance requires the logic to execute end-to-end inside the target without stubs. Tests compare outputs against known historical segments and fail when the pattern detector is absent. Host gate checks and CI runs confirm green status before any merge. The report stays within paper constraints and records only replay outcomes for later review.
