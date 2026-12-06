# Specify Simulation Time Step Api Contrac

<!-- drafted by the CIOS dev queue (job #2154, model tier large); merged on green CI, reported -->
## Specify simulation time-step API contract for engineering apps

This section defines the required API contract for simulation time-step handling in CIOS engineering applications. The contract supports future discrete-event simulators written in CIOS languages by establishing clear rules for time advancement, event scheduling, and state transitions. All implementations must operate only on paper or testnet environments with no mainnet activity, real wallets, keys, or live operations permitted.

The contract requires a minimal set of functions to query current simulation time, advance by fixed or variable steps, and register callbacks for discrete events. Time values use integer ticks to avoid floating-point drift in kernel contexts. Engineering apps integrate this contract through the existing VFS and proc layers to ensure portability across x86-64, aarch64, and riscv64 targets.

Adoption of the contract reduces integration errors when extending CIOS with simulator modules. It aligns with observed kernel patterns for heap management, scheduling, and device abstraction. Documentation updates remain additive only and must pass CI checks before merge. This approach enables reliable simulator development while respecting load limits and avoiding redundant changes.
