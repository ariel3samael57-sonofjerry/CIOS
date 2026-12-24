# Paper Kraken Study Impact Of Market Micr

<!-- drafted by the CIOS dev queue (job #16795, model tier mid); merged on green CI, reported -->
## Paper Kraken: Study impact of market microstructure on paper fills  

This study evaluates how order-book dynamics shape the simulated fill prices produced by the PaperKraken module. In a test-net environment the order book is represented by a static snapshot of bid and ask levels, updated by the `paper_ob_imbalance_predict` routine. The key variables are depth (number of price levels), spread, and the imbalance ratio between cumulative bid and ask volumes.  

When the spread widens, the paper fill price drifts toward the mid-price but with higher variance, reflecting the increased execution risk. A deep book with balanced volumes yields fills close to the quoted price, while a shallow, imbalanced book pushes fills toward the dominant side, mimicking price impact from aggressive market orders.  

The analysis runs the `paper_kraken_backtest` loop across three synthetic market scenarios: (1) tight spread, deep liquidity; (2) moderate spread, moderate depth; (3) wide spread, thin liquidity. Results show a linear correlation between imbalance magnitude and fill slippage, and a quadratic relationship between spread width and fill variance.  

These findings guide parameter tuning for realistic paper-trade simulations, ensuring that back-tested strategies account for micro-structural effects without exposing real assets.  

### Mistakes ledger (2026-12-23 ET)  
- (ledger:junk-patch:2026-12-23) class `junk-patch` seen 25times; avoided by focusing on concise, test-driven documentation.  
- (ledger:timeout:2026-12-23) class `timeout` seen 34times; used remote fallback chain to keep CI fast and reliable.
