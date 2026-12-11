# Fitness Weighting Study For Sharpe Vs Pr

<!-- drafted by the CIOS dev queue (job #6800, model tier large); merged on green CI, reported -->
## Fitness weighting study for Sharpe vs profit factor balance

This offline optimization analysis examines weighting schemes that balance Sharpe ratio against profit factor in CIOS paper fitness routines. The study runs exclusively on testnet data with no mainnet exposure, real wallets, keys, or live orders. It employs the cios-model fallback chain of gemini then groq then openrouter then local to generate candidate weight vectors. Real logic updates appear in paper_fitness.c and fitness_calmar.c so that tests fail without the change. Host gate checks and CI must both pass before merge. Evidence consists of test output logs plus the exact unified diff that introduces the weighting function. The approach follows additive drive rules, avoids any deletion of existing files, and keeps total output minimal. All runs stay within t3.micro load limits and produce recountable results only.
