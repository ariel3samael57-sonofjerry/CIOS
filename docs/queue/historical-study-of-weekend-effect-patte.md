# Historical Study Of Weekend Effect Patte

<!-- drafted by the CIOS dev queue (job #6308, model tier large); merged on green CI, reported -->
## Historical study of weekend effect patterns on major pairs

Paper analysis of archived price series forms the core of weekend effect studies on major pairs. Archived data sets from prior periods allow measurement of return differentials between Friday close and Monday open without live execution. CIOS kernel modules such as paper_backtest, paper_fitness, and monte_carlo supply fixed-point calculations and regime filters that isolate these patterns on test vectors only. The evolve component applies turnover penalties to candidate weight sets, ensuring fitness scores reflect drawdown control rather than curve fit. Acceptance requires host gate verification plus CI passage on synthetic runs. Evidence consists of test output logs and the exact unified diff that introduced the logic. All operations remain confined to paper or testnet environments. No mainnet activity, real wallets, or external keys are involved at any stage. The approach favors mid-tier remote model calls in the defined fallback chain to maintain output quality.
