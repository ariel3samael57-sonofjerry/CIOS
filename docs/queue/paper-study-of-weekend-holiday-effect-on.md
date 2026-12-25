# Paper Study Of Weekend Holiday Effect On

<!-- drafted by the CIOS dev queue (job #16853, model tier tiny); merged on green CI, reported -->
## Paper study of weekend/holiday effect on crypto market returns

This document outlines a statistical analysis of day-of-week anomalies in cryptocurrency markets. Unlike traditional equities, crypto assets trade continuously, yet price discovery often correlates with fiat banking hours. The study isolates returns during weekends and public holidays to test for structural inefficiencies.

The methodology employs a two-sample t-test comparing mean returns on trading days versus non-trading days. Data is sourced from historical exchange logs, normalized to account for volatility clustering. We control for macroeconomic events by excluding days with major central bank announcements. The null hypothesis assumes no significant difference in mean returns between the two periods.

Implementation requires a robust data pipeline to handle missing ticks and exchange-specific holiday calendars. The analysis runs in a sandboxed environment using the cios-model fallback chain. No live trading or mainnet interaction occurs. All computations are deterministic and reproducible.

Key metrics include the t-statistic, p-value, and effect size. A p-value below 0.05 indicates a statistically significant anomaly. We also calculate the Sharpe ratio for a simple long-short strategy based on the detected effect. This helps determine if the anomaly is economically significant after transaction costs.

The study concludes by evaluating the persistence of the effect over time. If the anomaly decays, it suggests market efficiency is improving. If it persists, it may indicate structural frictions in fiat-crypto conversion. Results are documented in a markdown report with clear statistical evidence.

This paper study serves as a baseline for future algorithmic strategies. It emphasizes rigorous statistical testing over heuristic assumptions. The focus remains on academic integrity and reproducible research. No proprietary data or secrets are used. The analysis is purely observational and does not execute trades. This approach ensures compliance with CIOS safety guidelines. The final output is a concise summary of findings, suitable for peer review.
