#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t power_budget_mw;
    uint32_t thermal_limit_c;
    uint32_t current_power_mw;
    uint32_t current_temp_c;
    bool active;
} cios_power_state_t;

void cios_power_init(cios_power_state_t *state, uint32_t budget_mw, uint32_t limit_c) {
    if (!state) return;
    state->power_budget_mw = budget_mw;
    state->thermal_limit_c = limit_c;
    state->current_power_mw = 0;
    state->current_temp_c = 0;
    state->active = true;
}

bool cios_power_check(cios_power_state_t *state) {
    if (!state || !state->active) return false;
    if (state->current_power_mw > state->power_budget_mw) return false;
    if (state->current_temp_c >= state->thermal_limit_c) return false;
    return true;
}

void cios_power_throttle(cios_power_state_t *state, uint32_t reduction_mw) {
    if (!state || !state->active) return;
    if (state->current_power_mw > reduction_mw) {
        state->current_power_mw -= reduction_mw;
    } else {
        state->current_power_mw = 0;
    }
}

void cios_power_update(cios_power_state_t *state, uint32_t power_mw, uint32_t temp_c) {
    if (!state || !state->active) return;
    state->current_power_mw = power_mw;
    state->current_temp_c = temp_c;
    if (power_mw > state->power_budget_mw || temp_c >= state->thermal_limit_c) {
        state->active = false;
    }
}

void cios_power_reset(cios_power_state_t *state) {
    if (!state) return;
    state->active = true;
    state->current_power_mw = 0;
    state->current_temp_c = 0;
}
