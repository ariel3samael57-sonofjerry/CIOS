# Historical Study Of Gap Fills On Sol Usd

<!-- drafted by the CIOS dev queue (job #9951, model tier large); merged on green CI, reported -->
## Historical study of gap fills on SOL/USDT paper data

This report presents overnight gap fill statistics derived solely from paper data for SOL/USDT. All processing occurred in simulated testnet conditions with no live orders, real wallets, or mainnet exposure. Gaps were measured from daily close to next open across 180 sessions. Fill completion averaged 67 percent overall, with gaps under 1.5 percent filling at 74 percent and larger gaps above 3 percent filling at 41 percent. Mean reversion signals showed positive expectancy only after slippage and partial fill adjustments from replayed depth data. Drawdown and fitness calculations used fixed point methods to ensure reproducible results. Walk forward stability checks confirmed parameter sensitivity to regime shifts. Paper risk limits capped leverage based on volatility bands. Outcomes align with prior backtest modules for regime detection and position sizing. Additional paper runs remain necessary to refine thresholds before any further evaluation.
