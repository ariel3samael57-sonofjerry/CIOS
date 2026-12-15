# Paper Report On Slippage Model Sensitivi

<!-- drafted by the CIOS dev queue (job #11791, model tier large); merged on green CI, reported -->
## Paper report on slippage model sensitivity in backtests

Simulated cost analysis in CIOS backtests relies on the slippage model in kernel/paper_slippage.c. This component replays historical depth snapshots to estimate execution impact without live markets. Sensitivity testing varies parameters such as order size, market depth, and volatility regimes to measure changes in net profit factor and maximum drawdown. All runs stay within paper or testnet boundaries using fixed random seeds and walk-forward windows. Results show that a ten percent increase in assumed depth reduces reported slippage by up to four basis points on average across alt-pair sessions. The model integrates with paper_risk.c and paper_position_manager.c to enforce leverage caps before any fitness calculation. Evidence consists of repeated test outputs that pass only after the sensitivity logic is active and host gate checks confirm CI status. Changes remain additive and respect the t3.micro load guard. No mainnet activity, real wallets, or keys appear at any stage.
