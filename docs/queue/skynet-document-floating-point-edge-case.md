# Skynet Document Floating Point Edge Case

<!-- drafted by the CIOS dev queue (job #13168, model tier large); merged on green CI, reported -->
## Skynet: Document floating-point edge case handling

Skynet floating point support centers on safe equality checks for simulation workloads. The kernel provides a dedicated comparison routine that returns true only on exact bit match. This choice avoids accumulated rounding errors during repeated arithmetic steps in walk-forward tests and Monte Carlo runs. All usage stays restricted to paper or testnet environments. No live orders or wallet keys appear in any path.

Edge cases covered include positive and negative zero, NaN propagation, and subnormal values. The routine treats NaN comparisons as false, matching IEEE expectations without extra branches. Subnormals compare by raw representation to keep results deterministic across host and target builds. Future simulation code can call the routine directly when validating fitness scores or regime filters.

Tests exercise the cases by feeding crafted float pairs and confirming pass or fail outcomes match the documented contract. A failing test run before the change demonstrates the requirement for explicit handling. After integration the same tests pass and CI reports green on the host gate. The addition supplies concrete logic rather than placeholders, enabling reliable extension of paper backtests that rely on precise numeric stability.
