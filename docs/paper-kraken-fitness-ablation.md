## Paper Kraken: Fitness ablation study on transaction cost terms

This paper-only study ablates transaction cost coefficients in the Kraken fitness function. Baseline uses fixed fee=0.001, slippage=0.0005. Variant A removes fee term. Variant B zeros slippage. Variant C halves both.

Metrics tracked: Sharpe ratio, max drawdown, turnover. All runs use historical testnet data only. No live orders or keys.

Expected outcome: fee term dominates in high-turnover regimes. Results logged to Drive for CI review. Acceptance requires green scheduler and test_vectors pass.
