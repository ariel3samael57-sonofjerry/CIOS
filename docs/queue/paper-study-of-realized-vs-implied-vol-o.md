# Paper Study Of Realized Vs Implied Vol O

<!-- drafted by the CIOS dev queue (job #10006, model tier large); merged on green CI, reported -->
## Paper study of realized vs implied vol on altcoin options
This document records a historical analysis of realized versus implied volatility for altcoin options using only paper data and testnet environments. All work stays within CIOS version 0.99.0 kernel sources under the freestanding C11 constraints. The study draws on existing modules such as paper_fitness.c, paper_mae.c, and monte_carlo.c to compute rolling volatility surfaces from archived price series without any live execution paths.
Cios-model processes the dataset through the ordered fallback chain of gemini, groq, openrouter, and local inference. Each step validates outputs against fixed test vectors before advancing. Real logic resides in the target functions that compare realized standard deviation to implied levels extracted from option chains. Tests exercise these paths directly and fail when the comparison routines are absent or bypassed.
Host gate checks and CI runs remain green only after the changes pass. Evidence consists of the recorded test output and the minimal unified diff that introduces the comparison logic. The analysis produces summary statistics on volatility spreads across selected altcoin pairs while enforcing the paper-only boundary at every layer.
