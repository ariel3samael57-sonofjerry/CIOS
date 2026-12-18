/* Simulation timestep API stub for SEAL stdlib */
#ifndef SEAL_STD_SIMULATION_H
#define SEAL_STD_SIMULATION_H

/* Set the simulation timestep (in seconds). */
static inline void seal_set_timestep(double dt) {
    (void)dt;
}

/* Get the current simulation timestep. Returns 0.0 if not set. */
static inline double seal_get_timestep(void) {
    return 0.0;
}

/* Advance simulation by one timestep. Returns 0 on success. */
static inline int seal_advance_timestep(void) {
    return 0;
}

#endif /* SEAL_STD_SIMULATION_H */
