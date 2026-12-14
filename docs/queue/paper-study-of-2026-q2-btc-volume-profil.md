# Paper Study Of 2026 Q2 Btc Volume Profil

<!-- drafted by the CIOS dev queue (job #10095, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q2 BTC volume profile clustering

This paper-only historical analysis examines volume profile clustering for BTC during Q2 2026 using CIOS kernel components. The study processes archived market data through paper backtest modules in kernel/paper_backtest.c and kernel/walkforward.c. Clustering logic runs inside evolve.c with fixed-point fitness calculations that weight turnover and drawdown metrics. All execution stays on test vectors and local simulation paths. The cios-model processes queries via the ordered fallback chain of gemini, groq, openrouter, and local inference when remote endpoints are unavailable. No live orders, wallets, or mainnet connections occur at any stage. Acceptance requires functional changes in the target files, passing host gate checks, and green CI results after the patch applies cleanly. Evidence consists of test output logs and the unified diff that demonstrates the added clustering routine. The work follows additive documentation rules and avoids any overwrite of existing Drive entries.
