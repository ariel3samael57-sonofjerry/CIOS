/* Ichimoku Cloud Breakout Indicator - Paper Kraken */
/* Freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>

#define ICHIMOKU_TENKAN 9
#define ICHIMOKU_KIJUN 26
#define ICHIMOKU_SENKOU_B 52
#define ICHIMOKU_DISPLACEMENT 26

typedef struct {
    double tenkan_sen;
    double kijun_sen;
    double senkou_span_a;
    double senkou_span_b;
    double chikou_span;
    double cloud_top;
    double cloud_bottom;
} ichimoku_t;

typedef struct {
    double high[ICHIMOKU_SENKOU_B];
    double low[ICHIMOKU_SENKOU_B];
    double close[ICHIMOKU_SENKOU_B];
    size_t idx;
    size_t count;
} ichimoku_state_t;

static inline double max_double(double a, double b) { return a > b ? a : b; }
static inline double min_double(double a, double b) { return a < b ? a : b; }

static double highest_high(const double *arr, size_t len, size_t start) {
    double h = arr[start];
    for (size_t i = 1; i < len; i++) {
        size_t idx = (start + i) % ICHIMOKU_SENKOU_B;
        if (arr[idx] > h) h = arr[idx];
    }
    return h;
}

static double lowest_low(const double *arr, size_t len, size_t start) {
    double l = arr[start];
    for (size_t i = 1; i < len; i++) {
        size_t idx = (start + i) % ICHIMOKU_SENKOU_B;
        if (arr[idx] < l) l = arr[idx];
    }
    return l;
}

void ichimoku_init(ichimoku_state_t *st) {
    st->idx = 0;
    st->count = 0;
}

int ichimoku_update(ichimoku_state_t *st, double high, double low, double close, ichimoku_t *out) {
    st->high[st->idx] = high;
    st->low[st->idx] = low;
    st->close[st->idx] = close;
    st->idx = (st->idx + 1) % ICHIMOKU_SENKOU_B;
    if (st->count < ICHIMOKU_SENKOU_B) st->count++;

    if (st->count < ICHIMOKU_SENKOU_B) return 0;

    size_t start = (st->idx + ICHIMOKU_SENKOU_B - st->count) % ICHIMOKU_SENKOU_B;

    double tenkan_high = highest_high(st->high, ICHIMOKU_TENKAN, start);
    double tenkan_low = lowest_low(st->low, ICHIMOKU_TENKAN, start);
    out->tenkan_sen = (tenkan_high + tenkan_low) * 0.5;

    double kijun_high = highest_high(st->high, ICHIMOKU_KIJUN, start);
    double kijun_low = lowest_low(st->low, ICHIMOKU_KIJUN, start);
    out->kijun_sen = (kijun_high + kijun_low) * 0.5;

    out->senkou_span_a = (out->tenkan_sen + out->kijun_sen) * 0.5;

    double senkou_b_high = highest_high(st->high, ICHIMOKU_SENKOU_B, start);
    double senkou_b_low = lowest_low(st->low, ICHIMOKU_SENKOU_B, start);
    out->senkou_span_b = (senkou_b_high + senkou_b_low) * 0.5;

    out->cloud_top = max_double(out->senkou_span_a, out->senkou_span_b);
    out->cloud_bottom = min_double(out->senkou_span_a, out->senkou_span_b);

    size_t chikou_idx = (st->idx + ICHIMOKU_SENKOU_B - ICHIMOKU_DISPLACEMENT) % ICHIMOKU_SENKOU_B;
    out->chikou_span = st->close[chikou_idx];

    return 1;
}

int ichimoku_breakout_bullish(const ichimoku_t *ik, double close) {
    return (close > ik->cloud_top) && (ik->tenkan_sen > ik->kijun_sen) && (close > ik->chikou_span);
}

int ichimoku_breakout_bearish(const ichimoku_t *ik, double close) {
    return (close < ik->cloud_bottom) && (ik->tenkan_sen < ik->kijun_sen) && (close < ik->chikou_span);
}

int ichimoku_cloud_twist(const ichimoku_t *ik) {
    return (ik->senkou_span_a > ik->senkou_span_b) ? 1 : -1;
}
#include <stdbool.h>

bool ichimoku_cloud_breakout(const double *tenkan, const double *kijun,
                             const double *span_a, const double *span_b,
                             size_t n) {
    if (n < 2) return false;
    double prev_close = tenkan[n-2];
    double curr_close = tenkan[n-1];
    double prev_kijun = kijun[n-2];
    double curr_kijun = kijun[n-1];
    bool above_cloud = curr_close > span_a[n-1] && curr_close > span_b[n-1];
    bool cross_up = prev_close <= prev_kijun && curr_close > curr_kijun;
    return above_cloud && cross_up;
}
