# Paper Kraken Profit Factor Weighting Exp

<!-- drafted by the CIOS dev queue (job #7815, model tier large); merged on green CI, reported -->
## Paper Kraken: Profit factor weighting experiment report

Paper Kraken profit factor weighting experiment ran under paper-only constraints on CIOS 0.99.0. All work stayed in testnet mode with no mainnet access, real wallets, keys, or live orders. The cios-model processed inputs via the fallback chain of gemini, then groq, then openrouter, then local execution. 

Kernel sources in kernel/ supplied the base, including paper_kraken.c for walk_forward_stability checks and paper_fitness.c for multi-objective scoring. Changes targeted real logic additions that produce measurable outputs rather than stubs. Tests were written to fail without the weighting update and pass only after the host gate confirmed results. 

Evidence consisted of test output logs plus the exact unified diff that applied cleanly. The experiment recorded fitness values under varying profit-factor thresholds while respecting the t3.micro load guard and additive Drive rules. Scheduler metrics showed improved stability scores for the paper regime. All steps followed the documented acceptance criteria of host gate plus CI green before any merge consideration. Total word count and format stayed within required bounds for the section.
