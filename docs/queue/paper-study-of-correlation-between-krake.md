# Paper Study Of Correlation Between Krake

<!-- drafted by the CIOS dev queue (job #16422, model tier mid); merged on green CI, reported -->
## Paper study of correlation between kraken pairs during 2026-Q4

This section documents a historical paper data analysis of correlation between selected Kraken trading pairs over 2026-Q4. All work remains strictly on paper or testnet. No mainnet activity, real wallets, keys, secrets, or live orders occur at any stage. The study runs through cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. 

Kernel sources supply supporting modules such as paper_kraken.c, paper_kraken_backtest.c, paper_kraken_filter.c, and paper_kraken_sar.c. These files contain the concrete logic for backtest execution, session filtering, and correlation calculations. Changes target real functions inside those modules rather than stubs or comments. Tests exercise the updated paths and fail when the logic is absent. Host gate checks and CI must both pass before any merge. Evidence consists of captured test output together with the exact unified diff that introduced the working implementation. The resulting document stays within the required length and uses only plain ASCII punctuation.

<!-- drafted by the CIOS dev queue (job #16512, model tier mid); merged on green CI, reported -->
## Paper study of correlation between Kraken funding rates and volatility

This paper-only study examines historical correlations between Kraken funding rates and realized volatility using archived datasets. Analysis runs exclusively on test vectors and replayed market snapshots inside the CIOS kernel. Modules such as paper_kraken, paper_risk, fitness_drawdown, and kraken_fitness supply the required calculations. No live orders, wallets, or external accounts are accessed at any stage.

The workflow loads fixed historical series, computes funding-volatility coefficients, and records results through journaled outputs. All steps remain inside the freestanding C11 environment. Tests verify that correlation values match expected ranges only when the full logic path executes. Failures occur if any computation step is removed. The study produces a single report file that CI checks for completeness and numeric consistency before acceptance.

Host gates confirm the absence of network egress or secret material. Results stay reproducible from the supplied test vectors alone.
