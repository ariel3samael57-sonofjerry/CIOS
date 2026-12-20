#include <stdint.h>

/*
 * On-Balance Volume (OBV)
 * Paper-only indicator for strategy evolution.
 * No mainnet, no real wallets, no secrets.
 */

typedef struct {
    int64_t value;
    int64_t prev_close;
    int initialized;
} ObvState;

void obv_init(ObvState *state) {
    state->value = 0;
    state->prev_close = 0;
    state->initialized = 0;
}

int64_t obv_update(ObvState *state, int64_t close, int64_t volume) {
    if (!state->initialized) {
        state->prev_close = close;
        state->value = 0;
        state->initialized = 1;
        return state->value;
    }

    if (close > state->prev_close) {
        state->value += volume;
    } else if (close < state->prev_close) {
        state->value -= volume;
    }
    /* if close == prev_close, OBV unchanged */

    state->prev_close = close;
    return state->value;
}

int64_t obv_get(const ObvState *state) {
    return state->value;
}
