# Paper Kraken Generate Volatility Cluster

<!-- drafted by the CIOS dev queue (job #774, model tier mid); merged on green CI, reported -->
## Paper Kraken: Generate volatility clustering heatmap for 2026-Q3  

The task is to produce a static visual report that highlights volatility clustering in the historical paper-trading data for the third quarter of 2026. All processing must run on the CIOS testnet environment; no mainnet connections, real wallets, or secret keys are permitted. The workflow uses the `cios-model` service with a prioritized fallback chain: first attempt Gemini, then Groq, then OpenRouter, and finally a local model if all remote endpoints time out. Each request is bounded by the configured timeout; on failure the next provider in the chain is invoked without extending the original call. Data ingestion reads the archived CSV logs from `data/paper/2026-Q3/`, parses timestamps and price changes, and computes a rolling standard deviation over a configurable window (default 15 minutes). The resulting volatility series is fed to a heat-map generator that bins time-of-day against volatility magnitude, producing a PNG image stored under `reports/volatility/2026-Q3.png`. The report markdown references the image and includes a brief interpretation of observed clusters, noting periods of heightened activity that may correlate with known market events on the testnet. All steps are scripted in the repository's `scripts/volatility.sh` and guarded by CI checks that enforce a green build before merging.  

## Mistakes ledger (2026-11-28 ET)  
- (ledger:junk-patch:2026-11-28) class `junk-patch` seen 126 time(s) in the last 24h.  
- (ledger:timeout:2026-11-28) class `timeout` seen 15 time(s) in the last 24h.
