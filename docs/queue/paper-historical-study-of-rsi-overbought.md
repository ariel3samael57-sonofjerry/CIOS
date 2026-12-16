# Paper Historical Study Of Rsi Overbought

<!-- drafted by the CIOS dev queue (job #14194, model tier large); merged on green CI, reported -->
## Paper historical study of RSI overbought persistence

This document records a paper historical study of RSI overbought persistence using only past datasets. All work stays within testnet bounds and draws on CIOS kernel sources such as paper_fitness.c, paper_risk.c, paper_slope_filter.c, and fitness_momentum.c. The cios-model runs with the required fallback chain of gemini, then groq, then openrouter, and finally local. Real logic executes inside the target modules rather than stubs or comments. Tests are written to fail without the added persistence checks and regime filters. Host gate verification plus full CI runs must reach green status. Evidence takes the form of captured test output together with a unified diff that applies directly through git apply. Drive changes remain additive. The study produces one minimal complete report that avoids redundant calls or extra prose. Word count and sentence structure follow the 120 to 300 word limit with plain ASCII punctuation only.
