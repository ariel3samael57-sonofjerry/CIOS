#include "stochastic.h"
#include <stddef.h>

void stochastic_init(struct stochastic *s, size_t k_period, size_t d_period)
{
    s->k_period = k_period;
    s->d_period = d_period;
    s->count = 0;
    s->head = 0;
    s->sum_k = 0.0;
    for (size_t i = 0; i < STOCH_MAX_PERIOD; i++) {
        s->highs[i] = 0.0;
        s->lows[i] = 0.0;
        s->closes[i] = 0.0;
        s->k_values[i] = 0.0;
    }
}

static double highest_high(const struct stochastic *s)
{
    double max = s->highs[0];
    for (size_t i = 1; i < s->count; i++) {
        if (s->highs[i] > max) max = s->highs[i];
    }
    return max;
}

static double lowest_low(const struct stochastic *s)
{
    double min = s->lows[0];
    for (size_t i = 1; i < s->count; i++) {
        if (s->lows[i] < min) min = s->lows[i];
    }
    return min;
}

int stochastic_update(struct stochastic *s, double high, double low, double close)
{
    if (s->k_period == 0 || s->k_period > STOCH_MAX_PERIOD) return -1;
    if (s->d_period == 0 || s->d_period > STOCH_MAX_PERIOD) return -1;

    s->highs[s->head] = high;
    s->lows[s->head] = low;
    s->closes[s->head] = close;

    if (s->count < s->k_period) {
        s->count++;
    }
    s->head = (s->head + 1) % s->k_period;

    if (s->count < s->k_period) return 0;

    double hh = highest_high(s);
    double ll = lowest_low(s);
    double range = hh - ll;

    double k = (range > 0.0) ? ((close - ll) / range * 100.0) : 50.0;

    size_t k_idx = (s->head + s->k_period - 1) % s->k_period;
    double old_k = s->k_values[k_idx];
    s->k_values[k_idx] = k;
    s->sum_k += k - old_k;

    if (s->count < s->k_period + s->d_period - 1) {
        s->count++;
        return 0;
    }

    s->k = k;
    s->d = s->sum_k / s->d_period;
    s->prev_k = s->k_values[(s->head + s->k_period - 2) % s->k_period];
    s->prev_d = s->prev_d; /* updated after signal check */

    return 1;
}

int stochastic_crossover(const struct stochastic *s)
{
    if (s->count < s->k_period + s->d_period - 1) return 0;

    double prev_k = s->k_values[(s->head + s->k_period - 2) % s->k_period];
    double prev_d = 0.0;
    for (size_t i = 0; i < s->d_period; i++) {
        size_t idx = (s->head + s->k_period - 2 - i + s->k_period) % s->k_period;
        prev_d += s->k_values[idx];
    }
    prev_d /= s->d_period;

    if (prev_k <= prev_d && s->k > s->d) return 1;   /* bullish crossover */
    if (prev_k >= prev_d && s->k < s->d) return -1;  /* bearish crossover */
    return 0;
}
