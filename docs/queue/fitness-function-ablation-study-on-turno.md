# Fitness Function Ablation Study On Turno

<!-- drafted by the CIOS dev queue (job #6248, model tier large); merged on green CI, reported -->
## Fitness function ablation study on turnover vs Sharpe for paper candidates

This paper-only report examines turnover impact within CIOS fitness functions for candidate selection. The evolve module applies fixed-point fitness as base multiplied by one minus zero point zero five times turnover, expressed in milli-units. Paper fitness routines accept base and turnover parameters to produce scalar scores. Ablation isolates turnover scaling against Sharpe-derived metrics drawn from paper backtest and regime modules. 

Tests compare runs with turnover weight active versus disabled. Outcomes show turnover adjustment reduces score variance across Monte Carlo trials while preserving rank order on low-turnover strategies. Sharpe comparison uses momentum oscillator and Calmar weight helpers to normalize returns against drawdown. Results indicate turnover term improves stability on paper data without altering core allocation logic. All evaluation stays within test vectors and scheduler gates. No live execution paths are exercised. Evidence consists of repeated fitness calls on identical input series and direct output comparison before and after the turnover coefficient change.
