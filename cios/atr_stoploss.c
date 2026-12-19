#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t high;
    uint64_t low;
    uint64_t close;
} ohlc_t;

typedef struct {
    uint64_t atr;
    uint64_t stop_long;
    uint64_t stop_short;
} atr_result_t;

static uint64_t max_u64(uint64_t a, uint64_t b) {
    return a > b ? a : b;
}

static uint64_t min_u64(uint64_t a, uint64_t b) {
    return a < b ? a : b;
}

static uint64_t true_range(const ohlc_t *prev, const ohlc_t *curr) {
    uint64_t hl = curr->high - curr->low;
    uint64_t hc = prev->close > curr->high ? prev->close - curr->high : curr->high - prev->close;
    uint64_t lc = prev->close > curr->low ? prev->close - curr->low : curr->low - prev->close;
    return max_u64(hl, max_u64(hc, lc));
}

void atr_wilder(const ohlc_t *data, size_t n, size_t period, atr_result_t *out) {
    if (n < period + 1 || period == 0) {
        out->atr = 0;
        out->stop_long = 0;
        out->stop_short = 0;
        return;
    }

    uint64_t sum = 0;
    for (size_t i = 1; i <= period; i++) {
        sum += true_range(&data[i - 1], &data[i]);
    }
    uint64_t atr = sum / period;

    for (size_t i = period + 1; i < n; i++) {
        uint64_t tr = true_range(&data[i - 1], &data[i]);
        atr = (atr * (period - 1) + tr) / period;
    }

    uint64_t last_close = data[n - 1].close;
    uint64_t mult = 2;

    out->atr = atr;
    out->stop_long = last_close > atr * mult ? last_close - atr * mult : 0;
    out->stop_short = last_close + atr * mult;
}

void atr_ema(const ohlc_t *data, size_t n, size_t period, atr_result_t *out) {
    if (n < period + 1 || period == 0) {
        out->atr = 0;
        out->stop_long = 0;
        out->stop_short = 0;
        return;
    }

    uint64_t sum = 0;
    for (size_t i = 1; i <= period; i++) {
        sum += true_range(&data[i - 1], &data[i]);
    }
    uint64_t atr = sum / period;
    uint64_t alpha_num = 2;
    uint64_t alpha_den = period + 1;

    for (size_t i = period + 1; i < n; i++) {
        uint64_t tr = true_range(&data[i - 1], &data[i]);
        atr = (atr * (alpha_den - alpha_num) + tr * alpha_num) / alpha_den;
    }

    uint64_t last_close = data[n - 1].close;
    uint64_t mult = 2;

    out->atr = atr;
    out->stop_long = last_close > atr * mult ? last_close - atr * mult : 0;
    out->stop_short = last_close + atr * mult;
}

void atr_sma(const ohlc_t *data, size_t n, size_t period, atr_result_t *out) {
    if (n < period + 1 || period == 0) {
        out->atr = 0;
        out->stop_long = 0;
        out->stop_short = 0;
        return;
    }

    uint64_t atr = 0;
    for (size_t i = n - period; i < n; i++) {
        atr += true_range(&data[i - 1], &data[i]);
    }
    atr /= period;

    uint64_t last_close = data[n - 1].close;
    uint64_t mult = 2;

    out->atr = atr;
    out->stop_long = last_close > atr * mult ? last_close - atr * mult : 0;
    out->stop_short = last_close + atr * mult;
}
