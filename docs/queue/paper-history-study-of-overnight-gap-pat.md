# Paper History Study Of Overnight Gap Pat

<!-- drafted by the CIOS dev queue (job #3012, model tier large); merged on green CI, reported -->
## Paper history study of overnight gap patterns on Kraken pairs

This document records a focused examination of overnight gap patterns across selected Kraken trading pairs. The work supports volatility clustering analysis intended for the risk module. All activity stays within paper or testnet boundaries. No mainnet connections, real wallets, or live orders are used. Historical price records are ingested through existing paper backtest paths and evaluated against correlation limits defined in paper risk routines. Gap statistics feed into fitness calculations that run under the evolve framework. Output remains additive and is stored only in queue documents. The study draws on kernel components such as paper_fitness.c and paper_risk.c for metric computation. Results are reviewed for consistency with prior test vector outcomes before any further integration steps.

<!-- drafted by the CIOS dev queue (job #3142, model tier large); merged on green CI, reported -->
## Paper history study of overnight gap patterns on BTC/USDT

This paper-only report examines historical overnight gap patterns in BTC/USDT price data from public test sources. The study focuses on volatility clustering observed across multiple daily close-to-open intervals. Gaps are measured as the percentage difference between prior close and next open, with emphasis on magnitude, direction, and subsequent intraday resolution.

Analysis covers clustered periods where large gaps coincide with elevated volume and rapid mean reversion within the first trading hour. Smaller gaps show weaker clustering and longer persistence before normalization. All computations remain on simulated datasets with no live execution or external accounts involved.

Findings indicate that gap size correlates with prior session volatility but does not predict sustained directional moves beyond the immediate open. Clustering strength varies by time of week, with weekend gaps exhibiting higher variance than weekday transitions. Results are recorded for later integration into kernel scheduling and paper backtest modules.

The report avoids any mainnet references and confines outputs to internal test vectors. Further sections will compare gap statistics against Bollinger band deviations and correlation limits already present in the paper risk utilities.
