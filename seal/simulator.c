/* Simple circuit simulator stepping loop */
/* This file is part of the CIOS kernel testnet implementation. */

#include <stddef.h>

/* Minimal circuit representation for simulation.
 * `states` holds the current boolean values of each node.
 * `next_states` holds the computed values for the next tick.
 * `n` is the number of nodes.
 *
 * The simulation step simply swaps the buffers, assuming that
 * an external routine has already populated `next_states` based on
 * the current `states`. This keeps the stepping logic independent
 * of any specific gate implementation, suitable for unit tests.
 */
typedef struct {
    int *states;
    int *next_states;
    size_t n;
} seal_circuit;

/* Perform a single simulation step.
 * Copies `next_states` into `states`. If the buffers are the same
 * pointer, the function does nothing, allowing callers to reuse
 * a single buffer for both current and next values.
 */
static inline void seal_step(seal_circuit *c) {
    if (!c || !c->states || !c->next_states || c->n == 0)
        return;
    if (c->states == c->next_states)
        return;
    for (size_t i = 0; i < c->n; ++i) {
        c->states[i] = c->next_states[i];
    }
}

/* Helper to initialize a circuit structure.
 * Returns 0 on success, non‑zero on allocation failure.
 */
static inline int seal_circuit_init(seal_circuit *c, int *states, int *next_states, size_t n) {
    if (!c || !states || !next_states)
        return -1;
    c->states = states;
    c->next_states = next_states;
    c->n = n;
    return 0;
}

/* Expose symbols for external linkage. */
__attribute__((visibility("default"))) void seal_step(seal_circuit *c);
__attribute__((visibility("default"))) int seal_circuit_init(seal_circuit *c, int *states, int *next_states, size_t n);

/* End of simple circuit simulator. */
