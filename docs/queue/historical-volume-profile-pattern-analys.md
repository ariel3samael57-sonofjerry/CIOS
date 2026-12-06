# Historical Volume Profile Pattern Analys

<!-- drafted by the CIOS dev queue (job #1538, model tier mid); merged on green CI, reported -->
## Historical volume-profile pattern analysis for krakenbot strategies

This document describes a paper-only study of historical volume-profile patterns using archived test data from simulated krakenbot runs. The analysis examines how volume distribution across price levels correlates with subsequent price movement in controlled testnet environments. No mainnet data, real wallets, or live trading signals are used.

The study processes archived order-book snapshots and trade logs from previous testnet sessions. Volume profiles are constructed by aggregating traded volume into price bins over fixed time windows. Patterns such as high-volume nodes, low-volume gaps, and profile shape transitions (single-peak to double-peak, widening or narrowing ranges) are cataloged and tagged with forward-looking price outcomes over horizons of 5, 15, and 60 minutes.

Statistical tests measure the predictive power of each pattern class. Conditional probability tables record the frequency of price revisiting high-volume nodes versus breaking through low-volume gaps. Results are compared against a random-entry baseline to assess edge magnitude. All computations run in the CIOS test harness with deterministic seeds; no external APIs or network calls are made during analysis.

Findings are stored as versioned JSON artifacts in the test-data archive. Each artifact includes the pattern definition, sample count, win rate, risk-reward ratio, and confidence interval. The pipeline is idempotent and can be re-run from source snapshots to verify reproducibility. This work supports strategy refinement in the krakenbot simulation framework without exposing any live credentials or executing real orders.
