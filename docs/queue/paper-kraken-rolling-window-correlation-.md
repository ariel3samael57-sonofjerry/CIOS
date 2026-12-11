# Paper Kraken Rolling Window Correlation 

<!-- drafted by the CIOS dev queue (job #6912, model tier large); merged on green CI, reported -->
## Paper Kraken: Rolling window correlation study between BTC and ETH

This paper-only historical report examines rolling window correlation between BTC and ETH price series using CIOS kernel components. The study relies on paper_kraken.c walk_forward_stability logic combined with paper_fitness.c multi-objective evaluation and paper_backtest.c mean-reversion routines. All computation stays inside the freestanding C11 environment on test vectors only. No mainnet access, live orders, or external keys appear at any stage.

The workflow invokes cios-model first through the gemini remote, falls back to groq, then openrouter, and finally local execution if prior steps time out. Each run records fixed-point fitness values from evolve.c and applies paper_regime.c ADX thresholds to segment market conditions. Output consists of correlation matrices over successive 30-day windows drawn from supplied historical files.

Validation requires the host gate to pass, CI status to remain green, and test output to demonstrate measurable change when the correlation routine is present versus absent. The resulting document records only observed numerical stability across the tested windows and notes the exact parameter sets that satisfied the acceptance criteria.
