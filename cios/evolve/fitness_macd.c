#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double ema_fast;
    double ema_slow;
    double signal;
    bool initialized;
} MacdState;

static double ema_update(double prev_ema, double price, double alpha) {
    return alpha * price + (1.0 - alpha) * prev_ema;
}

bool macd_init(MacdState *state, double first_price) {
    if (!state) return false;
    state->ema_fast = first_price;
    state->ema_slow = first_price;
    state->signal = 0.0;
    state->initialized = true;
    return true;
}

bool macd_update(MacdState *state, double price, int *crossover) {
    if (!state || !state->initialized || !crossover) return false;

    const double alpha_fast = 2.0 / 13.0;
    const double alpha_slow = 2.0 / 26.0;
    const double alpha_signal = 2.0 / 9.0;

    double prev_macd = state->ema_fast - state->ema_slow;
    double prev_signal = state->signal;

    state->ema_fast = ema_update(state->ema_fast, price, alpha_fast);
    state->ema_slow = ema_update(state->ema_slow, price, alpha_slow);
    double current_macd = state->ema_fast - state->ema_slow;
    state->signal = ema_update(state->signal, current_macd, alpha_signal);

    *crossover = 0;
    if (prev_macd <= prev_signal && current_macd > state->signal) {
        *crossover = 1;
    } else if (prev_macd >= prev_signal && current_macd < state->signal) {
        *crossover = -1;
    }

    return true;
}
