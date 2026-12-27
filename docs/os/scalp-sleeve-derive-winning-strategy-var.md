# Scalp Sleeve Derive Winning Strategy Var

<!-- drafted by the CIOS dev queue (job #15019, model tier mid); merged on green CI, reported -->
## Design

The scalp sleeve derives winning strategy variants by analyzing graded performance data. The system processes 73 graded sessions, identifying patterns where shadow execution yields a positive edge of 9.55. This derivation process filters out underperforming variants, retaining only those that demonstrate consistent profitability in paper trading environments.

The core logic resides in the kernel module responsible for strategy evaluation. It calculates fitness metrics based on return, volatility, and drawdown. Variants are ranked using a multi-objective fitness function that balances risk and reward. The system applies strict thresholds to ensure only robust strategies proceed to the next phase.

Implementation requires real logic, not stubs. The derivation algorithm must execute actual calculations on the graded data. Tests verify that the system correctly identifies winning variants and rejects losing ones. These tests fail if the derivation logic is missing or incorrect, ensuring the feature is fully implemented.

The host gate validates the derived strategies before deployment. CI checks confirm that the code compiles and passes all unit tests. Evidence includes test output showing successful derivation and the diff demonstrating the new logic. This approach ensures that only proven strategies are used in the scalp sleeve, maintaining the integrity of the trading system.

The design prioritizes accuracy and reliability. By focusing on graded data and shadow performance, the system minimizes risk while maximizing potential returns. The derivation process is deterministic, ensuring consistent results across runs. This stability is crucial for a trading system that operates in fast-paced markets.

Documentation reflects these design principles, providing clear guidance on how the scalp sleeve works. Users can understand the derivation process and trust the results. The system remains transparent, with all calculations visible and verifiable. This transparency builds confidence in the strategy selection process.
