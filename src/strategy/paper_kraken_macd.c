#include <stdint.h>
#include <stddef.h>

#define EMA_PERIOD_FAST 12
#define EMA_PERIOD_SLOW 26
#define EMA_PERIOD_SIGNAL 9
#define MACD_HISTORY_LEN 32

typedef struct {
    double ema_fast;
    double ema_slow;
    double ema_signal;
    double histogram[MACD_HISTORY_LEN];
    size_t hist_idx;
    int initialized;
} macd_state_t;

static double ema_update(double ema, double price, int period)
{
    double k = 2.0 / (period + 1.0);
    return ema + k * (price - ema);
}

void macd_init(macd_state_t *st)
{
    st->ema_fast = 0.0;
    st->ema_slow = 0.0;
    st->ema_signal = 0.0;
    st->hist_idx = 0;
    st->initialized = 0;
    for (size_t i = 0; i < MACD_HISTORY_LEN; i++) {
        st->histogram[i] = 0.0;
    }
}

int macd_update(macd_state_t *st, double price, double *out_histogram, double *out_slope)
{
    if (!st->initialized) {
        st->ema_fast = price;
        st->ema_slow = price;
        st->initialized = 1;
        return 0;
    }

    st->ema_fast = ema_update(st->ema_fast, price, EMA_PERIOD_FAST);
    st->ema_slow = ema_update(st->ema_slow, price, EMA_PERIOD_SLOW);

    double macd_line = st->ema_fast - st->ema_slow;
    st->ema_signal = ema_update(st->ema_signal, macd_line, EMA_PERIOD_SIGNAL);

    double histogram = macd_line - st->ema_signal;
    st->histogram[st->hist_idx] = histogram;
    st->hist_idx = (st->hist_idx + 1) % MACD_HISTORY_LEN;

    if (out_histogram) *out_histogram = histogram;

    size_t prev_idx = (st->hist_idx + MACD_HISTORY_LEN - 1) % MACD_HISTORY_LEN;
    double slope = histogram - st->histogram[prev_idx];
    if (out_slope) *out_slope = slope;

    return 1;
}

int macd_histogram_momentum_filter(const macd_state_t *st, double min_slope)
{
    if (!st->initialized) return 0;

    size_t curr_idx = (st->hist_idx + MACD_HISTORY_LEN - 1) % MACD_HISTORY_LEN;
    size_t prev_idx = (st->hist_idx + MACD_HISTORY_LEN - 2) % MACD_HISTORY_LEN;

    double current_hist = st->histogram[curr_idx];
    double prev_hist = st->histogram[prev_idx];
    double slope = current_hist - prev_hist;

    return (slope > min_slope) && (current_hist > 0.0);
}
