# Draft Spec For Units Aware Tensor Type I

<!-- drafted by the CIOS dev queue (job #6279, model tier large); merged on green CI, reported -->
## Draft spec for units-aware tensor type in AI lang

CIOS version 0.99.0 provides kernel sources in kernel/ for a freestanding C11 environment. Several components already support simulation and fitness evaluation on paper or testnet data only. Files such as evolve.c, paper_fitness.c, cios_monte_carlo.c, fitness_drawdown.c, and monte_carlo.c implement fixed-point calculations, drawdown checks, and regime detection without live execution paths. A units-aware tensor type would extend these capabilities inside the AI lang layer to attach physical or financial units to tensor elements. This addition enables future tooling for consistent simulation replay and multi-objective evaluation while remaining strictly within testnet and paper constraints. No mainnet access, wallet operations, or secret material appear in any listed source. The type would integrate with existing journal and syscall mechanisms to log unit-checked operations. All changes must keep CI green and respect the documented load limits on t3.micro class hardware.
