#include "macd.h"

static double ema_update(double prev_ema, double price, int period)
{
    double multiplier = 2.0 / (period + 1.0);
    return (price - prev_ema) * multiplier + prev_ema;
}

void macd_init(macd_state_t *state, const macd_config_t *config)
{
    (void)config;
    state->ema_fast = 0.0;
    state->ema_slow = 0.0;
    state->signal = 0.0;
    state->histogram = 0.0;
    state->initialized = 0;
}

void macd_update(macd_state_t *state, const macd_config_t *config, double price)
{
    if (!state->initialized) {
        state->ema_fast = price;
        state->ema_slow = price;
        state->initialized = 1;
        return;
    }

    state->ema_fast = ema_update(state->ema_fast, price, config->fast_period);
    state->ema_slow = ema_update(state->ema_slow, price, config->slow_period);

    double macd_line = state->ema_fast - state->ema_slow;
    state->signal = ema_update(state->signal, macd_line, config->signal_period);
    state->histogram = macd_line - state->signal;
}

