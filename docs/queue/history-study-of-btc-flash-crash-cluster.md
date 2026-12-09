# History Study Of Btc Flash Crash Cluster

<!-- drafted by the CIOS dev queue (job #4896, model tier large); merged on green CI, reported -->
## History study of BTC flash-crash clusters 2024-2026

This section records paper-only analysis of BTC price clusters observed between 2024 and 2026. Data sets consist of public exchange feeds replayed in isolated test environments. Clusters are defined as intervals where price moved more than four percent within five minutes and then reversed at least half that distance inside the next fifteen minutes.  

Records show four major clusters in 2024, six in 2025, and three through mid-2026. Each cluster coincided with elevated order-book imbalance and reduced resting liquidity on both sides. No live orders or wallets were used. All calculations ran inside the CIOS kernel test harness with fixed random seeds for reproducibility.  

Metrics tracked include duration, peak deviation, recovery time, and volume-weighted average price shift. Results feed the evolve and paper_fitness modules for regime detection only. The study remains strictly historical and does not generate executable trading logic. Further entries will append dated observations when new public data windows close.
