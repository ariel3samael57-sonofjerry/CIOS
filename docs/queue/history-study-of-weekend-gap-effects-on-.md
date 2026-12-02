# History Study Of Weekend Gap Effects On 

<!-- drafted by the CIOS dev queue (job #1510, model tier large); merged on green CI, reported -->
## History study of weekend gap effects on paper position sizing

This document reviews archived testnet data to analyze how weekend market gaps impact paper position sizing. The study uses historical records from the CIOS paper trading environment. No mainnet data, real wallets, or live orders are included. The analysis focuses on the period between Friday close and Monday open.

The data shows that weekend gaps often exceed standard daily volatility bands. In the archived testnet logs, positions sized for normal intraday volatility frequently triggered stop-loss orders during the gap. This resulted in slippage that was not present in the theoretical model. The study compares three sizing strategies: fixed dollar, percentage of equity, and volatility-adjusted.

Volatility-adjusted sizing performed best in the paper environment. By reducing position size when weekend gap probability was high, the strategy minimized drawdowns. The fixed dollar strategy suffered the most significant losses during large gaps. Percentage of equity showed moderate performance but still experienced higher slippage than the volatility-adjusted approach.

The findings suggest that paper trading systems should incorporate weekend gap risk into their sizing algorithms. The CIOS kernel's paper trading module should update its default sizing logic to account for this factor. This change will improve the accuracy of the paper trading results. The study does not recommend any changes to live trading parameters. All conclusions are based solely on the archived testnet data. The next step is to implement the volatility-adjusted sizing in the paper trading module. This will allow for a more realistic simulation of market conditions. The study is complete and ready for review. No further data collection is needed for this specific analysis. The results are consistent with previous studies on gap risk. The CIOS team should proceed with the implementation of the new sizing logic.
