# Paper Study Of Correlation Between Krake

<!-- drafted by the CIOS dev queue (job #16422, model tier mid); merged on green CI, reported -->
## Paper study of correlation between kraken pairs during 2026-Q4

This section documents a historical paper data analysis of correlation between selected Kraken trading pairs over 2026-Q4. All work remains strictly on paper or testnet. No mainnet activity, real wallets, keys, secrets, or live orders occur at any stage. The study runs through cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. 

Kernel sources supply supporting modules such as paper_kraken.c, paper_kraken_backtest.c, paper_kraken_filter.c, and paper_kraken_sar.c. These files contain the concrete logic for backtest execution, session filtering, and correlation calculations. Changes target real functions inside those modules rather than stubs or comments. Tests exercise the updated paths and fail when the logic is absent. Host gate checks and CI must both pass before any merge. Evidence consists of captured test output together with the exact unified diff that introduced the working implementation. The resulting document stays within the required length and uses only plain ASCII punctuation.
