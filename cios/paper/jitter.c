#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t seed;
} JitterState;

static uint64_t xorshift64(uint64_t *state) {
    uint64_t x = *state;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *state = x;
    return x;
}

/*
 * Returns a latency in microseconds between min_us and max_us.
 * Uses a deterministic PRNG seeded by the state.
 */
uint64_t jitter_latency_us(JitterState *state, uint64_t min_us, uint64_t max_us) {
    if (state == NULL) {
        return min_us;
    }
    if (min_us >= max_us) {
        return min_us;
    }
    uint64_t range = max_us - min_us;
    uint64_t r = xorshift64(&state->seed);
    return min_us + (r % range);
}

void jitter_init(JitterState *state, uint64_t seed) {
    if (state == NULL) {
        return;
    }
    state->seed = seed;
    if (state->seed == 0) {
        state->seed = 0x853c49e6748fea9bULL;
    }
}

/*
 * Simulates a paper order execution with jitter.
 * Returns the simulated execution time in microseconds.
 */
uint64_t paper_execute_order(JitterState *state, uint64_t base_latency_us) {
    return jitter_latency_us(state, base_latency_us, base_latency_us * 2);
}
