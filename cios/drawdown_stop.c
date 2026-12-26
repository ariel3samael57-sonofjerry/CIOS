#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double initial_equity;
    double current_equity;
    double drawdown_threshold;
    bool position_open;
} DrawdownState;

bool drawdown_stop_check(DrawdownState *state) {
    if (!state || !state->position_open) {
        return false;
    }

    if (state->initial_equity <= 0.0) {
        return false;
    }

    double drawdown = (state->initial_equity - state->current_equity) / state->initial_equity;

    if (drawdown >= state->drawdown_threshold) {
        state->position_open = false;
        return true;
    }

    return false;
}

void drawdown_stop_reset(DrawdownState *state, double new_equity) {
    if (!state) {
        return;
    }

    state->initial_equity = new_equity;
    state->current_equity = new_equity;
    state->position_open = true;
}

void drawdown_stop_update(DrawdownState *state, double new_equity) {
    if (!state) {
        return;
    }

    state->current_equity = new_equity;
}
