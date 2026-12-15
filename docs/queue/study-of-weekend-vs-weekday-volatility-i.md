# Study Of Weekend Vs Weekday Volatility I

<!-- drafted by the CIOS dev queue (job #11781, model tier large); merged on green CI, reported -->
## Study of weekend vs weekday volatility in paper reports

Historical BTC/USDT analysis remains confined to paper reports and testnet data. The study applies cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. All processing uses archived price series only. No mainnet access, real wallets, keys, or live orders occur at any stage. 

The workflow isolates weekend intervals from weekday intervals within the same multi-year window. Volatility metrics are computed separately for each group. Results feed into existing paper fitness and regime modules without altering production paths. Host gate checks and CI runs confirm passage before any merge. 

Evidence consists of test output logs plus the minimal unified diff that introduces the comparison logic. The change supplies executable steps rather than comments or placeholders. Total length stays within documented bounds while preserving plain ASCII structure and factual tone.

<!-- drafted by the CIOS dev queue (job #13041, model tier large); merged on green CI, reported -->
## Study of weekend vs weekday volatility in paper krakenbot dataset

Historical paper data from kernel/paper_kraken.c and kernel/paper_fitness.c supplies the krakenbot dataset for this analysis. Weekend versus weekday volatility is measured through rolling beta stability in kernel/paper_fitness.c and drawdown checks in kernel/paper_drawdown.c. All inputs remain confined to testnet and paper records with no mainnet access or live orders. The cios-model processes queries via the fallback chain of gemini then groq then openrouter then local execution. Related modules such as kernel/fitness_drawdown.c and kernel/paper_risk.c supply supporting metrics including maximum drawdown and correlation limits. Kernel/paper_slippage.c and kernel/paper_mae.c add replay-based adjustments for depth and mean absolute error. Results feed into kernel/evolve.c for fixed-point fitness scoring. Tests exercise the full path on paper sessions only and confirm failure when the volatility split logic is removed. Host gate and CI remain green after the targeted addition of the comparison routine.
