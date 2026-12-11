# Paper Analysis Of Liquidation Cascade Si

<!-- drafted by the CIOS dev queue (job #7392, model tier large); merged on green CI, reported -->
## Paper analysis of liquidation cascade signatures on Kraken

Public data study of liquidation cascade signatures relies on historical Kraken order book snapshots and trade feeds. The analysis processes only archived records through CIOS paper backtest modules such as paper_backtest.c and paper_fitness.c. No live orders, no mainnet access, and no wallet keys are involved at any stage. 

Kernel components including evolve.c and fitness_es_tail.c supply fixed-point multi-objective scoring that weights drawdown and tail risk. Monte Carlo routines in cios_monte_carlo.c and strategy_robustness.c generate synthetic regimes to test cascade detection thresholds. All execution remains inside the test_vectors scheduler path that previously recorded the single documented success. 

Fallback model chain gemini then groq then openrouter then local ensures deterministic output without external secrets. Acceptance requires the host gate to confirm green CI status and failing tests that pass only after the documented logic change. Evidence consists of captured test output plus the minimal unified diff that introduces the cascade signature filter. The study stays strictly additive, respects the t3.micro load guard, and produces no runtime artifacts outside the paper environment.
