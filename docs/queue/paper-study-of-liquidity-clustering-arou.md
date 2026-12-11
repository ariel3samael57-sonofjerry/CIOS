# Paper Study Of Liquidity Clustering Arou

<!-- drafted by the CIOS dev queue (job #8044, model tier large); merged on green CI, reported -->
## Paper study of liquidity clustering around major news events

This paper-only study examines liquidity clustering around major news events to refine krakenbot filters. All work stays inside simulated testnet and paper trading bounds with no mainnet access or live orders. The analysis processes historical depth snapshots through fixed-point routines that compute volume concentration and spread tightening in short windows before and after events. Monte carlo runs with varied seeds measure robustness of detected clusters. Fitness scoring combines profit factor, drawdown, and regime stability to rank filter candidates. Results feed into position sizing and partial fill models that remain entirely offline. Walk-forward checks confirm parameter stability across date anchors. Output consists of updated filter thresholds only. The process follows host gate verification and CI checks before any document update. Total length and scope stay within documented paper constraints.
