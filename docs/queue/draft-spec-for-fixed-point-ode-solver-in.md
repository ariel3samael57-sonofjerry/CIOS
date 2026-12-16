# Draft Spec For Fixed Point Ode Solver In

<!-- drafted by the CIOS dev queue (job #14667, model tier large); merged on green CI, reported -->
## Draft spec for fixed-point ODE solver in SEAL naming timestep hooks

The CIOS kernel version 0.99.0 supplies fixed-point primitives in skynet_fp.c and evolve.c for fitness values expressed in milli-units. Paper fitness modules in paper_fitness.c, fitness_drawdown.c, and related files already compute regime penalties and drawdown metrics from return series. An engineering gap remains for simulation workloads that need ordinary differential equation integration under fixed-point constraints. The draft spec places the solver inside SEAL layers and requires explicit timestep hook names that match existing patterns in evolve.c and monte_carlo.c. All development stays limited to paper or testnet use. Real implementation logic must reside in the target files, accompanied by tests that fail without the change. Host gate checks and CI must remain green. The approach favors additive changes only and avoids any mainnet, wallet, or key references.
