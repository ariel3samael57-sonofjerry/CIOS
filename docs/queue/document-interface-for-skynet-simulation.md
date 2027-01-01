# Document Interface For Skynet Simulation

<!-- drafted by the CIOS dev queue (job #17486, model tier mid); merged on green CI, reported -->
## Skynet Simulation Stepper Interface for External Solvers

The Skynet simulation stepper exposes a deterministic, single-threaded interface that external solvers invoke to advance the evolutionary loop by one generation. The stepper owns the population buffer, fitness evaluator, and mutation operator; solvers supply only the selection policy and optional hyperparameter updates. Each call to `skynet_step(pop, pop_size, policy_fn, hp)` runs evaluation, applies the caller's selection function to produce the next generation, mutates offspring in place, and returns the new best fitness and population diversity metrics. The function is reentrant only across distinct population buffers; concurrent calls on the same buffer are undefined.

Solvers register a selection callback matching `typedef void (*select_fn)(individual *dst, const individual *src, size_t n, void *ctx)`. The context pointer passes solver-specific state such as tournament size or Pareto front references. Hyperparameters arrive as a packed `skynet_hp` struct containing mutation rate, crossover probability, and diversity pressure in fixed-point milli-units. The stepper validates ranges and clamps outliers before use.

The stepper writes a compact audit record to the kernel journal on every generation: generation index, best fitness, mean fitness, diversity index, and wall-clock microseconds. External tooling reads this stream via the existing journal syscall to reconstruct run histories without solver cooperation. No network, filesystem, or dynamic allocation occurs inside the stepper; all buffers are pre-allocated by the caller. This design keeps the critical path pure and testable on bare metal or in the hosted test harness.
