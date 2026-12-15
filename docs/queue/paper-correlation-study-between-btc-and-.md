# Paper Correlation Study Between Btc And 

<!-- drafted by the CIOS dev queue (job #12440, model tier large); merged on green CI, reported -->
## Paper correlation study between BTC and ETH 1h returns

This section documents a paper-only correlation study between BTC and ETH one-hour returns using historical data analysis. All work remains restricted to testnet and paper environments with no mainnet access, real wallets, keys, or live orders permitted at any stage. The implementation relies on cios-model invoked through the fallback chain of gemini followed by groq, then openrouter, and finally local execution when prior options are unavailable. 

Kernel components such as paper_fitness.c, paper_backtest.c, and fitness_drawdown.c supply the required rolling beta and drawdown logic. Changes must introduce real executable paths rather than stubs or comments alone. Tests are required to fail in the absence of the update, after which host gate verification and CI must both report green status. Evidence consists of captured test output together with the exact unified diff that produced the passing result. The study output stays within the documented limits of 120 to 300 words and uses only plain ASCII punctuation.
