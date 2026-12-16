# Draft Simulation Stepping Interface Cont

<!-- drafted by the CIOS dev queue (job #14635, model tier large); merged on green CI, reported -->
## Draft simulation stepping interface contract for Skynet

This section defines the paper-only simulation stepping interface contract for Skynet components in CIOS version 0.99.0. The contract governs controlled iteration over simulation states in kernel modules such as evolve.c, paper_fitness.c, walkforward.c, and fitness_drawdown.c. It requires real logic for step advancement, state capture, and rollback within the target files. No mainnet activity, real wallets, keys, or live orders are permitted under any condition.

The interface supports sequential execution of paper backtests and regime checks using data from files including paper_backtest.c, paper_risk.c, and monte_carlo.c. Each step must update internal counters, apply fitness calculations, and record outcomes without external dependencies. Acceptance criteria demand that tests fail in the absence of the implemented logic, followed by host gate verification and green CI results. Evidence consists of captured test output paired with the exact unified diff that introduced the change.

Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local execution when needed. All operations remain confined to testnet or paper environments. The contract enforces additive updates only and prohibits any deletion or overwrite of existing Drive content. Implementation must produce minimal, recountable diffs that apply cleanly via git apply while respecting t3.micro load limits.
