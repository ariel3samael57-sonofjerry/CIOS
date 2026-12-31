# Lp Imp4 Concentrated Range Paper Sleeves

<!-- drafted by the CIOS dev queue (job #17629, model tier mid); merged on green CI, reported -->
## design

The LP-IMP4 sleeve manages concentrated liquidity positions for the WETH/USDC pair on paper execution. Two symmetric ranges are maintained simultaneously: a tight band at 10% around the active tick and a wider band at 20%. Each band receives half of the allocated capital. The tight band captures fee revenue during low-volatility periods while the wide band provides downside protection and continues earning fees when price drifts beyond the inner range.

Position rebalancing occurs when the spot price crosses the 8% threshold relative to the current center tick. At that point both bands recenter on the new price, preserving the 10% and 20% widths. Rebalance events are rate-limited to one per 12-hour window to avoid excessive simulated gas costs. Fee accrual is tracked per band using the Uniswap V3 math: fees collected equal the product of liquidity and fee growth delta since the last snapshot.

Impermanent loss is modeled at each rebalance by comparing the value of the current token reserves against a hold portfolio of the same initial composition. The sleeve reports three metrics per epoch: net fee income, impermanent loss, and combined PnL. Risk limits cap total exposure at 5% of portfolio equity and halt new positions when the 24-hour rolling volatility exceeds 120 bps. All calculations use fixed-point arithmetic with 18 decimals to match on-chain precision.
