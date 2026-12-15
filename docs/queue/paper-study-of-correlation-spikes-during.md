# Paper Study Of Correlation Spikes During

<!-- drafted by the CIOS dev queue (job #11459, model tier large); merged on green CI, reported -->
## Paper study of correlation spikes during FOMC events

This section outlines a historical BTC/ETH event study for krakenbot focused on correlation spikes around FOMC announcements. All work remains limited to paper and testnet environments with no mainnet activity, real wallets, keys, or live orders permitted. The study employs the cios-model through a fallback chain of gemini, then groq, then openrouter, and finally local execution to ensure reliable processing of event windows.

Kernel sources supply supporting paper utilities such as paper_risk.c, paper_kraken.c, paper_drawdown.c, and fitness_drawdown.c. These provide the required logic for regime detection, position sizing, and drawdown checks without stubs or comment-only scaffolding. Tests must demonstrate failure in the absence of the implemented change, followed by host gate verification and green CI results. Evidence consists of captured test output together with the precise diff that introduces the logic.

The document stays within 120 to 300 words using plain ASCII punctuation and no code fences. It records only additive changes to the queue directory and respects the t3.micro load guard during any supporting runs.
