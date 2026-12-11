# Generate Paper Report On Strategy Robust

<!-- drafted by the CIOS dev queue (job #8062, model tier large); merged on green CI, reported -->
## Generate paper report on strategy robustness to slippage assumptions

This paper-only sensitivity study examines strategy robustness to slippage assumptions using historical replay and monte carlo methods. All activity stays within testnet or paper bounds with no mainnet, real wallets, keys, secrets, or live orders permitted. The workflow calls cios-model through the ordered fallback of gemini, groq, openrouter, and local execution. Implementation places real logic inside target files such as kernel/paper_slippage.c for depth-snapshot slippage, kernel/slippage_replay.c for synthetic order-book replay, kernel/strategy_robustness.c for monte_carlo_robustness runs, and kernel/paper_backtest.c for mean-reversion cases. Tests must fail in the absence of the change. The host gate plus CI must both reach green status. Evidence consists of passing test output together with the exact unified diff that produced the result. Changes remain additive and respect the t3.micro load guard.
