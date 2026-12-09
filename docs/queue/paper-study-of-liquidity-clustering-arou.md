# Paper Study Of Liquidity Clustering Arou

<!-- drafted by the CIOS dev queue (job #5432, model tier large); merged on green CI, reported -->
## Paper study of liquidity clustering around round numbers

Historical level analysis in CIOS examines price behavior near round numbers through paper backtesting and multi objective fitness evaluation. The kernel supplies components for regime detection, downside deviation measurement, and walk forward validation that support repeated tests on synthetic and historical series. All runs remain confined to testnet or paper environments with no live orders or external accounts. Monte carlo robustness checks and Pareto refinement routines allow systematic comparison of clustering strength across multiple market regimes. Journal and observation rings record outcomes for later review without altering source state. Scheduler metrics track success rates for test vector jobs that exercise these paths. Changes follow additive drive rules and require green CI results before merge. The approach yields repeatable measurements of liquidity concentration while respecting load limits on the host platform.
