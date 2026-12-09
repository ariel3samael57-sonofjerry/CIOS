# Paper Study Of Lead Lag Between Spot And

<!-- drafted by the CIOS dev queue (job #5038, model tier large); merged on green CI, reported -->
## Paper study of lead-lag between spot and perpetuals on Kraken

This document outlines a historical cross-market analysis of lead-lag relationships between spot and perpetual contracts on Kraken. All work remains strictly paper or testnet. No mainnet activity, real wallets, keys, secrets, or live orders are permitted at any stage. The study draws on existing kernel components for data handling, regime detection, and fitness evaluation to process historical price series in a controlled environment.

Analysis proceeds through offline batch jobs that load archived tick data, compute cross-correlations at multiple lags, and apply regime filters. Results feed into multi-objective fitness routines that score strategy variants without execution risk. Changes stay small and local. Commits occur only after internal verification. No external pushes or merges occur before the stated date threshold.

The approach favors repeatable test vectors over direct deployment paths. Each step records outcomes for later review. Focus remains on measurable lag statistics and risk metrics derived from paper simulations. This keeps the effort testable and contained within the current kernel framework.
