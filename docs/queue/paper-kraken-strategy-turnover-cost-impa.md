# Paper Kraken Strategy Turnover Cost Impa

<!-- drafted by the CIOS dev queue (job #5203, model tier large); merged on green CI, reported -->
## Paper Kraken: Strategy turnover cost impact study

This paper historical study examines how frequent position changes in simulated trading strategies affect overall costs within the Paper Kraken environment. All analysis remains confined to testnet and paper-only data. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The evaluation uses cios-model routed through the fallback chain of gemini, then groq, then openrouter, and finally local execution when needed. Turnover is measured by counting entry and exit events per strategy run. Cost impact is derived from recorded spreads, slippage estimates, and fee schedules applied to each simulated trade.

Results show that strategies exceeding a moderate turnover threshold incur measurable degradation in net returns even when gross performance appears stable. Lower-turnover variants preserve more of the simulated edge after costs are subtracted. The study records outcomes across multiple market regimes drawn from historical paper feeds.

Host gate verification and test passage are required before any further extension of the analysis. All findings stay within the documented paper constraints.
