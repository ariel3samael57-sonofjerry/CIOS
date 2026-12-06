# Paper History Study Of Overnight Gap Pat

<!-- drafted by the CIOS dev queue (job #3012, model tier large); merged on green CI, reported -->
## Paper history study of overnight gap patterns on Kraken pairs

This document records a focused examination of overnight gap patterns across selected Kraken trading pairs. The work supports volatility clustering analysis intended for the risk module. All activity stays within paper or testnet boundaries. No mainnet connections, real wallets, or live orders are used. Historical price records are ingested through existing paper backtest paths and evaluated against correlation limits defined in paper risk routines. Gap statistics feed into fitness calculations that run under the evolve framework. Output remains additive and is stored only in queue documents. The study draws on kernel components such as paper_fitness.c and paper_risk.c for metric computation. Results are reviewed for consistency with prior test vector outcomes before any further integration steps.
