# Paper Backtest Study Of Mean Reversion H

<!-- drafted by the CIOS dev queue (job #13287, model tier large); merged on green CI, reported -->
## Paper backtest study of mean-reversion half-life on ETH/USDT

This section records a paper-only statistical study of mean-reversion half-life applied to ETH/USDT price series. All work stays inside the CIOS 0.99.0 kernel sources under kernel/. The study draws on paper_backtest.c for session framing, synth_mean_reversion.c for controlled series generation, and walkforward.c for expanding-window validation. No mainnet access, live orders, or wallet keys are used at any point.

The procedure runs cios-model with the required fallback chain of gemini, groq, openrouter, then local inference. Half-life estimates are computed from autocorrelation decay on synthetic and historical replay data only. Results feed into paper fitness metrics such as cios_fitness and paper_drawdown_check. Acceptance requires the logic to execute inside the target files, with tests that fail before the change and pass after, plus host gate and CI green. Evidence consists of captured test output and the exact unified diff that produced the update. All steps respect additive Drive rules and t3.micro load limits.
