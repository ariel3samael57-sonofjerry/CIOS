# Seal Document Simulation Timestep Api Co

<!-- drafted by the CIOS dev queue (job #16307, model tier large); merged on green CI, reported -->
## SEAL: Document simulation timestep API contract

The simulation timestep API defines the temporal resolution for paper trading and backtesting modules within the CIOS kernel. This contract ensures deterministic execution across all supported architectures, including x86_64, aarch64, and riscv64. The primary function accepts a fixed-point integer representing the timestep duration in milliseconds. This value must be positive and strictly less than the maximum session length defined in the configuration.

Input validation occurs before any state mutation. Invalid timesteps trigger a specific error code without modifying the simulation state. This prevents partial updates that could corrupt the equity curve or position tracking. The API returns a boolean indicating success. On success, the internal clock advances by exactly the specified duration. No floating-point arithmetic is used in the core timing logic to avoid precision drift over long-running simulations.

The contract mandates that all strategy modules consuming this API must handle edge cases where the timestep crosses session boundaries. Specifically, the API provides a flag indicating whether the current step includes an overnight gap. This flag allows strategies to adjust risk parameters appropriately. The documentation must clearly state that this API is for paper and testnet environments only. It does not support live trading or real wallet interactions.

Implementation details must remain consistent with the freestanding C11 standard. No dynamic memory allocation is permitted during timestep execution. All state changes must be atomic from the perspective of the scheduler. Tests must verify that repeated calls with the same timestep produce identical results. This determinism is critical for reproducible backtests and reliable fitness evaluation. The API contract also specifies the maximum number of timesteps per session to prevent infinite loops. Exceeding this limit results in a controlled halt and a diagnostic log entry. This ensures system stability even under faulty strategy logic.
