# Generate Paper Backtest Report On 2025 2

<!-- drafted by the CIOS dev queue (job #10251, model tier large); merged on green CI, reported -->
## Generate paper backtest report on 2025-2026 drawdown clusters

This paper-only study examines drawdown clusters in equity curves from 2025 through 2026 using historical replay data. The workflow invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution only if prior steps return no usable output. All runs stay within test vectors and simulated environments with no external connections or live positions.

The report generation logic resides in kernel/paper_backtest.c and kernel/fitness_drawdown.c. It computes cluster statistics by scanning consecutive periods where drawdown exceeds a configurable threshold, then records duration, magnitude, and recovery time. Acceptance requires the added functions to execute and produce measurable output on the supplied test vectors. Tests must fail when the new logic is removed, confirming the change supplies real behavior rather than comments or placeholders.

Host gate checks and CI must both pass before the report is considered complete. Evidence consists of captured test output showing cluster counts and the minimal unified diff that introduced the required calculations. The process follows additive documentation rules and avoids any overwrite of existing files.
