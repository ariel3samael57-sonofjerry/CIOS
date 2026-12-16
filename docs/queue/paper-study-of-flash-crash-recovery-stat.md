# Paper Study Of Flash Crash Recovery Stat

<!-- drafted by the CIOS dev queue (job #13942, model tier large); merged on green CI, reported -->
## Paper study of flash crash recovery statistics on major pairs

This section documents an offline analysis of flash crash recovery on major currency pairs using CIOS kernel paper modules. All work stays within testnet and paper constraints. No mainnet activity, live orders, or real keys are involved at any stage.

The study draws on existing kernel components such as paper_drawdown.c, paper_fitness.c, paper_risk.c, and fitness_drawdown.c to measure recovery intervals after simulated price shocks. Input data consists of historical tick series processed through walkforward and monte_carlo stubs. Metrics include maximum drawdown duration, recovery slope, and regime-switch penalty. The cios-model runs with the required fallback chain of gemini, groq, openrouter, then local inference to generate parameter sweeps.

Analysis remains additive to the Drive and produces only new log files under the paper directory. Tests exercise the full chain on synthetic series; failures occur when the recovery logic is absent. Host gate checks and CI must both pass before any merge. Evidence consists of captured test output plus the exact unified diff that introduced the measurement routine. The resulting statistics file stays under 300 lines and uses only plain ASCII output.
