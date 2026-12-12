# Study Of Fat Tail Events On Paper Equity

<!-- drafted by the CIOS dev queue (job #8953, model tier large); merged on green CI, reported -->
## Study of fat-tail events on paper equity curves

Paper or testnet data from 2026-Q3 shows fat-tail events affect equity curves through extreme drawdowns and tail shortfalls. Modules such as fitness_drawdown, fitness_es_tail, paper_mae, and paper_fitness compute maximum drawdown, expected shortfall, mean absolute error, and multi-objective scores on simulated series. These functions operate only on historical replay and synthetic paths with no live orders or keys. 

The study applies cios-model via the fallback chain of gemini, groq, openrouter, and local execution to generate regime labels and robustness checks. Acceptance requires real logic changes that produce failing tests without the update, followed by host gate verification and green CI. Evidence consists of test output logs and the exact diff that alters the target. All runs stay within t3.micro limits and use additive Drive updates only. Results feed into evolve fitness calculations and walk-forward stability tests for paper strategies.
