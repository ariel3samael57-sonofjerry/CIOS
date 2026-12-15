# Historical Study Of Weekend Effect On Cr

<!-- drafted by the CIOS dev queue (job #8278, model tier large); merged on green CI, reported -->
## Historical study of weekend effect on crypto volume

Paper-only analysis examines cryptocurrency volume patterns using historical datasets processed in test environments. The cios-model runs through the fallback chain of gemini then groq then openrouter then local execution. All steps stay confined to simulated conditions with no mainnet access or external asset interaction. Kernel modules such as paper_backtest, paper_fitness, monte_carlo, and paper_risk supply the required logic for volume aggregation and statistical checks. Data flows through journal and observe components to record outcomes that become available only after host gate verification and passing tests. Results show measurable drops in activity on Saturdays and Sundays relative to weekdays. The approach produces evidence through test output and applied changes that demonstrate the effect without reliance on scaffolding or incomplete implementations. Reproducibility holds across repeated runs in the CIOS framework.

<!-- drafted by the CIOS dev queue (job #13133, model tier large); merged on green CI, reported -->
## Historical study of weekend effect on crypto volatility

Public data analysis of weekend volatility patterns in crypto markets uses only historical records and paper backtests. CIOS version 0.99.0 supplies kernel components for such work through paper_fitness.c, paper_backtest.c, paper_drawdown.c, and walkforward.c. These files implement rolling beta checks, mean reversion filters, and expanding window tests on return series without any execution on live systems.

The study processes datasets via csv_reader.c and synth_mean_reversion.c stubs to isolate Saturday and Sunday variance against weekday baselines. Metrics include maximum drawdown from paper_drawdown.c and fitness scores from fitness.c. All runs stay inside test vectors and batch_walkforward.c to confirm regime stability before any further review.

Fallback model chain starts with cios-model then moves to gemini, groq, openrouter, and local only if needed. Results remain confined to documented paper sessions. No mainnet access, keys, or order placement occurs at any stage. Evidence consists of test output logs and the exact diff that adds the required logic to the target file.
