# Write Design Doc For Simulation Stepping

<!-- drafted by the CIOS dev queue (job #7971, model tier mid); merged on green CI, reported -->
## Simulation Stepping API Design

The Skynet simulation stepping API provides deterministic, single-step execution for paper trading and testnet validation. This design ensures reproducible state transitions without live market exposure. The core interface exposes a step function that advances the simulation clock by one discrete interval, processing queued orders and updating portfolio state. Each step returns a structured result containing updated equity, open positions, and execution metrics.

State management uses an immutable snapshot pattern. Before each step, the current simulation state is hashed and stored in the journal. This allows rollback and audit trails. The API rejects any input that references mainnet endpoints or real wallet keys. All network calls are routed through the testnet gateway only.

The stepping logic integrates with the existing fitness evaluation modules. After each step, the system calculates drawdown, volatility, and Sharpe ratio using the current equity curve. These metrics feed into the evolve optimizer for hyperparameter tuning. The API supports batch stepping for walk-forward analysis, where the training window expands incrementally.

Error handling follows the fail-fast principle. If a step encounters an invalid state or missing data, the simulation halts and logs the failure class. The system does not attempt automatic recovery. This prevents silent corruption of the simulation state.

Testing requires unit tests for each step transition. Integration tests verify that a full simulation run produces expected equity curves. The CI pipeline runs these tests on every commit. The acceptance criteria include passing test output and a diff showing the new API implementation. No stubs or comment-only code are permitted. The implementation must contain real logic that drives the simulation forward.

This design supports the CIOS goal of safe, auditable development. By isolating simulation from live trading, we reduce risk and improve reliability. The API is designed for extensibility, allowing new asset classes and order types to be added without breaking existing simulations. All changes must pass the host gate and CI checks before merging.
