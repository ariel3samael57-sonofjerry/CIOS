# Paper Study Of Volume Profile Clusters O

<!-- drafted by the CIOS dev queue (job #1593, model tier mid); merged on green CI, reported -->
## Paper study of volume profile clusters on BTC/USDT 2026-Q4

This study examines volume profile clusters on the BTC/USDT pair during the fourth quarter of 2026 using only historical test datasets. The analysis applies volume profile methodology to identify high-volume nodes, value areas, and low-volume nodes across daily and intraday timeframes. Data sources are restricted to public testnet feeds and archived exchange snapshots; no mainnet connections, live orders, or private keys are used.

The workflow uses cios-model with a fallback chain of gemini, groq, openrouter, and local inference to generate cluster annotations and statistical summaries. Each model call respects configured timeout caps and fails over to the next backend rather than extending a single request. Results are written to the test dataset directory under version control; no secrets or environment variables are committed.

Cluster detection follows a fixed-parameter histogram approach with tick-level aggregation. Value areas are defined at the 70th percentile of volume distribution. Low-volume nodes are flagged when volume falls below the 10th percentile across three consecutive sessions. Outputs include cluster coordinates, volume-weighted average prices, and session timestamps in CSV format for downstream verification.

Validation steps compare cluster stability across resampled windows and confirm that no live trading logic is invoked. The host gate runs unit tests on the parsing and aggregation modules before the document is marked complete. All artifacts remain in the paper/testnet scope.
