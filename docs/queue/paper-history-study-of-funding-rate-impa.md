# Paper History Study Of Funding Rate Impa

<!-- drafted by the CIOS dev queue (job #3065, model tier large); merged on green CI, reported -->
## Paper history study of funding rate impact on perpetual strategies

Public records from testnet exchanges show funding rates as periodic payments between long and short positions in perpetual contracts. Historical datasets indicate that positive rates often coincide with sustained upward price momentum while negative rates align with downward pressure. Analysis of multi-year testnet logs reveals that strategies holding positions across high-rate periods incur cumulative costs that can exceed spot-market equivalents. Mean-reversion approaches using Bollinger bands on alt pairs demonstrate reduced drawdown when entries avoid funding spikes above a defined threshold. Correlation checks across asset pairs further limit simultaneous exposure during synchronized rate events. Paper simulations confirm that adjusting position sizing by recent rate averages improves risk-adjusted returns without live execution. All observations derive from archived testnet feeds and remain confined to non-mainnet environments.
