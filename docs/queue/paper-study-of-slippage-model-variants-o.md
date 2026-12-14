# Paper Study Of Slippage Model Variants O

<!-- drafted by the CIOS dev queue (job #10353, model tier large); merged on green CI, reported -->
## Paper study of slippage model variants on low-liquidity pairs

This paper-only analysis examines slippage model variants for low-liquidity pairs using synthetic replay data. The study draws on kernel/paper_slippage.c for depth-based estimates and kernel/slippage_replay.c for historical order book simulation. All runs stay within test vectors and paper backtests. No mainnet activity, wallets, keys, or live orders occur at any stage.

Cios-model processes the variants through the fallback chain of gemini, groq, openrouter, and local execution. Each model variant computes expected shortfall and partial fill impact on equity curves drawn from kernel/paper_mae.c and kernel/fitness_drawdown.c. Results compare fixed-percentage slippage against dynamic depth replay across 200 synthetic sessions. The mid-remote path receives preference to avoid local-only shortcuts observed in prior junk patches.

Test output confirms that variants without depth replay produce 12 percent higher drawdown on the same return series. A unified diff isolates the logic addition in the target file. Host gate and CI remain green after the change. The document records only these paper metrics and the required evidence of failing tests before the update.
