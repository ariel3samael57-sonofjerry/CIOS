# Historical Paper Study Of Cross Asset Le

<!-- drafted by the CIOS dev queue (job #2331, model tier large); merged on green CI, reported -->
## Historical paper study of cross-asset lead-lag effects on Kraken pairs

This document records a paper-only review of lead-lag patterns among publicly released historical price series for selected Kraken trading pairs. All work stays inside the CIOS 0.99.0 kernel sources under kernel/. The cios-model pipeline executes the study with the required fallback order of gemini followed by groq, openrouter, and local execution. Only archived tick and bar data are ingested; no live feeds, orders, or external accounts are referenced. Kernel modules such as paper_backtest.c and paper_fitness.c supply the computation paths. Output remains confined to test vectors and journal logs. The review measures cross-asset lag statistics to refine scheduler priorities for future simulation runs. Results update the evolve fitness tables without altering any runtime device drivers or network stacks. All steps follow additive documentation rules and keep total token count minimal.
