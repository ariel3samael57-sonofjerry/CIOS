# Document Skynet Simulation Timestep Api 

<!-- drafted by the CIOS dev queue (job #11638, model tier large); merged on green CI, reported -->
## Document Skynet Simulation Timestep API Contract

The Skynet simulation timestep API contract defines rules for advancing states inside the CIOS kernel during paper or testnet runs. It relies on fixed point equality checks from skynet_fp.c and fitness logic in evolve.c that scales base values by turnover penalties in milli units. Timestep updates draw on event rings in observe.c and journal entries in journal.c to record each step without live side effects. Monte carlo robustness tests in monte_carlo.c and cios_monte_carlo.c supply repeated runs that validate strategy stability before any timestep commit. Paper fitness modules such as paper_fitness.c and paper_drawdown.c enforce drawdown limits and mean absolute error penalties on equity curves. All calls stay inside testnet_checker.c and local_vm_deploy.c boundaries. The contract requires additive changes only to kernel sources written in freestanding C11. Unified diffs must apply cleanly and CI must remain green. No mainnet paths or external keys are referenced at any point.
