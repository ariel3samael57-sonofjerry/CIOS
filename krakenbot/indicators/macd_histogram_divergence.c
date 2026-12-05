/* MACD Histogram Divergence Filter - Paper/Testnet Only */
/* Freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>

#define MACD_FAST_PERIOD 12
#define MACD_SLOW_PERIOD 26
#define MACD_SIGNAL_PERIOD 9
#define MAX_LOOKBACK 100

typedef struct {
    double fast_ema;
    double slow_ema;
    double signal_ema;
    double histogram;
    double prev_histogram;
    int initialized;
    int period_count;
} macd_state_t;

static double ema_update(double prev_ema, double value, int period) {
    double multiplier = 2.0 / (period + 1.0);
    return (value - prev_ema) * multiplier + prev_ema;
}

void macd_init(macd_state_t *state) {
    state->fast_ema = 0.0;
    state->slow_ema = 0.0;
    state->signal_ema = 0.0;
    state->histogram = 0.0;
    state->prev_histogram = 0.0;
    state->initialized = 0;
    state->period_count = 0;
}

int macd_update(macd_state_t *state, double price) {
    if (!state->initialized) {
        state->fast_ema = price;
        state->slow_ema = price;
        state->initialized = 1;
        state->period_count = 1;
        return 0;
    }

    state->fast_ema = ema_update(state->fast_ema, price, MACD_FAST_PERIOD);
    state->slow_ema = ema_update(state->slow_ema, price, MACD_SLOW_PERIOD);

    double macd_line = state->fast_ema - state->slow_ema;
    state->prev_histogram = state->histogram;
    state->signal_ema = ema_update(state->signal_ema, macd_line, MACD_SIGNAL_PERIOD);
    state->histogram = macd_line - state->signal_ema;
    state->period_count++;

    return 1;
}

int macd_histogram_divergence(const macd_state_t *state, double price, double prev_price) {
    if (state->period_count < MACD_SLOW_PERIOD + MACD_SIGNAL_PERIOD) {
        return 0;
    }

    int price_higher = price > prev_price;
    int hist_higher = state->histogram > state->prev_histogram;

    if (price_higher && !hist_higher) {
        return -1;
    }

    if (!price_higher && hist_higher) {
        return 1;
    }

    return 0;
}

double macd_get_histogram(const macd_state_t *state) {
    return state->histogram;
}

double macd_get_signal(const macd_state_t *state) {
    return state->signal_ema;
}

double macd_get_macd_line(const macd_state_t *state) {
    return state->fast_ema - state->slow_ema;
}

