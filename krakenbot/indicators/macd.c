int macd_hist_cross(const double *h, int n) {
  if (n < 2) return 0;
  if (h[n-2] <= 0 && h[n-1] > 0) return 1;
  if (h[n-2] >= 0 && h[n-1] < 0) return -1;
  return 0;
}
int macd_crossover(double macd, double signal) {
    static double prev_macd = 0.0;
    return macd_line - signal;
}

double macd_hist(double fast, double slow, double signal) {
    double macd_line = fast - slow;
    static double prev_signal = 0.0;
    int cross = ((prev_macd <= prev_signal && macd > signal) ||
                 (prev_macd >= prev_signal && macd < signal));
    prev_macd = macd;
    prev_signal = signal;
    return cross;
}

bool macd_crossover(double macd, double signal) {
    static double prev_macd = 0.0;
    static double prev_signal = 0.0;
    bool cross = (prev_macd <= prev_signal) && (macd > signal);
    prev_macd = macd;
    prev_signal = signal;
    return cross;
}
#include "macd.h"
int macd_crossover(double macd_line, double signal_line, double *prev) {
    int cross = 0;
    if (*prev <= 0.0 && macd_line > signal_line) cross = 1;
    else if (*prev >= 0.0 && macd_line < signal_line) cross = -1;
    *prev = macd_line - signal_line;
    return cross;
}

/* existing content preserved */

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

