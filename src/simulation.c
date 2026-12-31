// Basic simulation stepper loop for freestanding environment.
// Provides a simple runner that invokes a user-provided step function
// a specified number of times.

typedef void (*sim_step_fn)(void *ctx);

// Run the simulation for 'count' steps.
// 'step' is called with 'ctx' each iteration.
void sim_run(sim_step_fn step, void *ctx, unsigned int count) {
    for (unsigned int i = 0; i < count; ++i) {
        step(ctx);
    }
}
