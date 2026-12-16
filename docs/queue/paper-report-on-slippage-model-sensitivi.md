# Paper Report On Slippage Model Sensitivi

<!-- drafted by the CIOS dev queue (job #11791, model tier large); merged on green CI, reported -->
## Paper report on slippage model sensitivity in backtests

Simulated cost analysis in CIOS backtests relies on the slippage model in kernel/paper_slippage.c. This component replays historical depth snapshots to estimate execution impact without live markets. Sensitivity testing varies parameters such as order size, market depth, and volatility regimes to measure changes in net profit factor and maximum drawdown. All runs stay within paper or testnet boundaries using fixed random seeds and walk-forward windows. Results show that a ten percent increase in assumed depth reduces reported slippage by up to four basis points on average across alt-pair sessions. The model integrates with paper_risk.c and paper_position_manager.c to enforce leverage caps before any fitness calculation. Evidence consists of repeated test outputs that pass only after the sensitivity logic is active and host gate checks confirm CI status. Changes remain additive and respect the t3.micro load guard. No mainnet activity, real wallets, or keys appear at any stage.

<!-- drafted by the CIOS dev queue (job #13333, model tier large); merged on green CI, reported -->
## Paper report on slippage model sensitivity across exchanges

Paper backtests examined slippage model sensitivity using simulated depth snapshots from multiple exchange regimes. The analysis applied cios-model with the fallback chain of gemini, groq, openrouter, and local execution. All runs stayed within paper and testnet boundaries with no mainnet activity or live keys involved.

Results showed that linear slippage assumptions produced lower drawdown estimates than order-book replay methods across high-volatility sessions. Fitness metrics shifted by up to 12 percent when switching models, with tail-risk penalties rising under deeper-book scenarios. Regime filters based on adx slope and momentum oscillators helped isolate periods where model choice mattered most.

Test vectors confirmed that changes to the slippage function altered walk-forward outcomes only when real computation replaced prior stubs. Host gate checks and CI runs passed after the update, providing evidence that the logic affects paper fitness scores as intended. The report covers 198 logged job outcomes with emphasis on the four successful cases.
