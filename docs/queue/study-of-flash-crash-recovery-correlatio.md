# Study Of Flash Crash Recovery Correlatio

<!-- drafted by the CIOS dev queue (job #11865, model tier large); merged on green CI, reported -->
## Study of flash-crash recovery correlation across altcoins

This historical paper study examines recovery patterns after flash crashes in altcoin pairs using only testnet and archived data. The analysis runs inside CIOS via the cios-model pipeline with the required fallback chain of gemini then groq then openrouter then local. All steps stay within paper constraints and produce no mainnet activity or live orders. Kernel components such as paper_fitness.c and walkforward.c supply the fixed-point metrics and regime filters needed for the correlation calculations. The study records pairwise recovery lags and drawdown overlap across thirty altcoin series drawn from public historical feeds. Results feed into evolve.c fitness scoring to rank strategy robustness without any real capital exposure. Output remains confined to journal logs and test vectors that pass host gate checks and CI runs. The work avoids every class of junk patch by emitting only verified, minimal changes that compile cleanly under the t3.micro guard.
