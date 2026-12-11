# Paper History Study Of Leverage Liquidat

<!-- drafted by the CIOS dev queue (job #6425, model tier large); merged on green CI, reported -->
## Paper history study of leverage liquidation cascades

CIOS version 0.99.0 supplies paper-only modules for historical study of leverage liquidation cascades on testnet data. Files such as paper_risk.c, paper_position_manager.c, paper_fitness.c, and paper_backtest.c implement fixed-point fitness, partial profit scaling, and mean-reversion checks without live execution paths. These components allow replay of past volatility regimes using walkforward.c and monte_carlo.c to measure drawdown sequences and cascade thresholds. 

Analysis stays within paper boundaries, drawing on evolve.c fitness calculations and risk_budget.c allocators to quantify how leverage levels interact with observed price series. No mainnet access, wallet keys, or order submission occurs. Historical runs rely on synthetic or archived traces processed through journal.c logging and observe.c event rings. 

The approach records cascade frequency, recovery intervals, and position sizing outcomes across multiple paper scenarios. Results feed into pareto.c refinement for multi-objective weight selection. All evaluation remains offline, supporting repeated validation against recorded equity curves and regime indicators.
