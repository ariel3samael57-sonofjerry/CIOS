# Generate Paper Report On Flash Crash Rec

<!-- drafted by the CIOS dev queue (job #14292, model tier large); merged on green CI, reported -->
## Generate paper report on flash crash recovery patterns

This section outlines a paper-only study of flash crash recovery patterns. It draws exclusively on test datasets from kernel sources such as paper_fitness.c, paper_drawdown.c, paper_risk.c, and fitness_drawdown.c. All work stays within testnet bounds with no mainnet activity, real wallets, keys, or live orders permitted.

The process begins by invoking cios-model under the fallback chain gemini, then groq, then openrouter, then local. Real logic must be added to the target file so that tests fail without the change. Host gate checks and CI must both pass before any merge. Evidence consists of captured test output plus the exact unified diff that produced the result.

The study measures recovery latency, drawdown thresholds, and regime shifts using only the existing freestanding C11 functions for equity curves and tail metrics. Output remains a concise report file under 300 words that records observed patterns from the test vectors. No scaffolding, stubs, or comment-only edits are accepted. Every token in the resulting document earns its place through direct reference to measured values.
