/* Simulation stepper skeleton for paper/testnet only.
 * Freestanding C11, no libc dependencies.
 * Provides a minimal time integration interface.
 */

typedef struct {
    double time;
} simulation_stepper_t;

/* Initialise a stepper instance. Sets internal time to zero. */
static inline void simulation_stepper_init(simulation_stepper_t *s) {
    if (s) {
        s->time = 0.0;
    }
}

/* Advance the simulation by dt seconds. */
static inline void simulation_stepper_step(simulation_stepper_t *s, double dt) {
    if (s) {
        s->time += dt;
    }
}

/* Retrieve the current simulated time. */
static inline double simulation_stepper_time(const simulation_stepper_t *s) {
    return s ? s->time : 0.0;
}

/* Expose symbols for external linkage if needed. */
void simulation_stepper_init_public(simulation_stepper_t *s) { simulation_stepper_init(s); }
void simulation_stepper_step_public(simulation_stepper_t *s, double dt) { simulation_stepper_step(s, dt); }
double simulation_stepper_time_public(const simulation_stepper_t *s) { return simulation_stepper_time(s); }

