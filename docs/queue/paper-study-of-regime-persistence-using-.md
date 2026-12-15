# Paper Study Of Regime Persistence Using 

<!-- drafted by the CIOS dev queue (job #12925, model tier large); merged on green CI, reported -->
## Paper study of regime persistence using HMM on BTC

This section documents a paper-only study of hidden Markov model regime persistence applied to historical BTC price series from Kraken data feeds. The work runs exclusively inside the CIOS 0.99.0 kernel using paper_backtest, paper_regime, paper_fitness, and walkforward modules. All execution stays on test vectors and local replay logs; no live orders, wallets, or network keys are involved.

The study measures how HMM state durations affect rolling beta stability and maximum drawdown under the cios-model fallback chain. Gemini handles primary inference, with Groq, OpenRouter, and a local stub as successive fallbacks. Real logic resides in kernel/paper_regime.c and kernel/paper_fitness.c; acceptance requires that the associated test vectors fail when the regime filter is removed.

Host gate checks and CI status must both pass before any merge. Evidence consists of the failing test output without the change and the minimal unified diff that restores passing behavior. The resulting metrics feed directly into evolve fitness calculations for further paper refinement.
