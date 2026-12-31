#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int max_consecutive_losses;
    int current_consecutive_losses;
    bool halted;
} RiskState;

void risk_init(RiskState *state, int max_consecutive_losses) {
    state->max_consecutive_losses = max_consecutive_losses;
    state->current_consecutive_losses = 0;
    state->halted = false;
}

void risk_record_result(RiskState *state, bool is_loss) {
    if (state->halted) {
        return;
    }
    
    if (is_loss) {
        state->current_consecutive_losses++;
        if (state->current_consecutive_losses >= state->max_consecutive_losses) {
            state->halted = true;
        }
    } else {
        state->current_consecutive_losses = 0;
    }
}

bool risk_is_halted(const RiskState *state) {
    return state->halted;
}

void risk_reset(RiskState *state) {
    state->current_consecutive_losses = 0;
    state->halted = false;
}

int risk_get_consecutive_losses(const RiskState *state) {
    return state->current_consecutive_losses;
}
