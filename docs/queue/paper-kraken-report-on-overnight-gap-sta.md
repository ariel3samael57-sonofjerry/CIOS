# Paper Kraken Report On Overnight Gap Sta

<!-- drafted by the CIOS dev queue (job #14552, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on overnight gap statistics for futures

Paper Kraken provides a historical summary of overnight gap statistics drawn from futures price series. The analysis uses only paper or testnet data and remains confined to replay of recorded sessions. The function paper_overnight_gap_risk accepts a closing price and the subsequent opening price to compute gap size and direction. Results feed into downstream filters that adjust position sizing and risk budgets without live execution. 

All calculations stay inside the kernel paper modules and produce deterministic outputs for the same input vectors. Historical runs cover multiple contract months and report average gap magnitude, frequency of adverse moves, and correlation with session volume. Output tables list per-session statistics and aggregate metrics such as maximum observed gap and standard deviation. 

The implementation avoids any external network calls or wallet operations. Validation occurs through walk-forward tests that compare predicted gap risk against realized paper outcomes. When the measured gap exceeds the configured threshold the routine returns true, allowing the caller to reduce exposure or skip the session. Summary reports are emitted to the journal for later review.
