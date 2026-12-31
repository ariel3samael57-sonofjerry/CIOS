#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double adx;
    double plus_di;
    double minus_di;
    bool valid;
} adx_state_t;

static double max_val(double a, double b) {
    return a > b ? a : b;
}

static double min_val(double a, double b) {
    return a < b ? a : b;
}

static double abs_val(double x) {
    return x < 0 ? -x : x;
}

void adx_init(adx_state_t *state) {
    state->adx = 0.0;
    state->plus_di = 0.0;
    state->minus_di = 0.0;
    state->valid = false;
}

void adx_update(adx_state_t *state, double prev_high, double prev_low, double prev_close,
                double curr_high, double curr_low, double curr_close, int period) {
    if (period <= 0) return;

    double tr = max_val(curr_high - curr_low, max_val(abs_val(curr_high - prev_close), abs_val(curr_low - prev_close)));
    double plus_dm = (curr_high - prev_high) > (prev_low - curr_low) ? (curr_high - prev_high) : 0.0;
    double minus_dm = (prev_low - curr_low) > (curr_high - prev_high) ? (prev_low - curr_low) : 0.0;

    if (plus_dm < 0) plus_dm = 0;
    if (minus_dm < 0) minus_dm = 0;

    if (!state->valid) {
        state->tr_sum = tr;
        state->plus_dm_sum = plus_dm;
        state->minus_dm_sum = minus_dm;
        state->count = 1;
        state->valid = true;
    } else {
        state->tr_sum = (state->tr_sum * (period - 1) + tr) / period;
        state->plus_dm_sum = (state->plus_dm_sum * (period - 1) + plus_dm) / period;
        state->minus_dm_sum = (state->minus_dm_sum * (period - 1) + minus_dm) / period;
        state->count++;
    }

    if (state->tr_sum == 0.0) {
        state->plus_di = 0.0;
        state->minus_di = 0.0;
        state->adx = 0.0;
        return;
    }

    state->plus_di = 100.0 * state->plus_dm_sum / state->tr_sum;
    state->minus_di = 100.0 * state->minus_dm_sum / state->tr_sum;

    double di_sum = state->plus_di + state->minus_di;
    if (di_sum == 0.0) {
        state->adx = 0.0;
    } else {
        double dx = 100.0 * abs_val(state->plus_di - state->minus_di) / di_sum;
        if (state->count <= period) {
            state->adx = dx;
        } else {
            state->adx = (state->adx * (period - 1) + dx) / period;
        }
    }
}

bool adx_filter_pass(const adx_state_t *state, double threshold) {
    if (!state->valid) return false;
    return state->adx >= threshold;
}

bool adx_trend_up(const adx_state_t *state, double threshold) {
    if (!state->valid) return false;
    return state->adx >= threshold && state->plus_di > state->minus_di;
}

bool adx_trend_down(const adx_state_t *state, double threshold) {
    if (!state->valid) return false;
    return state->adx >= threshold && state->minus_di > state->plus_di;
}
