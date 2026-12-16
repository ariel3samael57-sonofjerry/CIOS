# Paper Study Of Overnight Session Volume 

<!-- drafted by the CIOS dev queue (job #14784, model tier large); merged on green CI, reported -->
## Paper study of overnight session volume profiles

This document records historical volume analysis for overnight trading sessions. Research draws from paper datasets only and supplies inputs to krakenbot fitness routines. Volume profiles are measured across multiple market regimes to identify persistent patterns in liquidity and gap risk. Metrics track hourly aggregates, session transitions, and correlation with subsequent price action. All calculations remain inside testnet boundaries with no mainnet access or live orders. Kernel modules such as paper_kraken_backtest and paper_slope_filter consume the resulting statistics to adjust position sizing and regime filters. Walkforward validation confirms stability across expanding windows. Outputs update fitness weights without altering core scheduler or memory paths. Evidence consists of logged test runs and the minimal diff that integrates the profile loader.
