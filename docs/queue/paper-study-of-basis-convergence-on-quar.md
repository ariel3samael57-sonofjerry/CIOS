# Paper Study Of Basis Convergence On Quar

<!-- drafted by the CIOS dev queue (job #7968, model tier large); merged on green CI, reported -->
## Paper study of basis convergence on quarterly futures

This section outlines a historical data study of basis convergence on quarterly futures contracts. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study employs the cios-model through a defined fallback chain of gemini, then groq, then openrouter, and finally local execution when needed.

Kernel components such as paper_backtest, paper_fitness, and paper_risk supply the required logic for position sizing, slippage replay, and multi-objective evaluation. These modules run against archived market snapshots only. Acceptance requires functional changes inside the target files, passing tests that fail without the update, and successful host gate verification plus green CI status. Evidence consists of test output logs together with the exact diff that produced the result. The approach follows established CIOS practices for minimal, additive documentation that avoids stubs or scaffolding.
