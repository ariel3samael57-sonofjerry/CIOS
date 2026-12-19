/* Freestanding C11 Hull Moving Average (HMA) indicator for paper testing */
#ifndef CIOS_KERNEL_PAPER_HMA_H
#define CIOS_KERNEL_PAPER_HMA_H

typedef unsigned long size_t;
typedef long long int64_t;

static inline size_t paper_isqrt(size_t n) {
    if (n == 0) return 0;
    size_t x0 = n / 2;
    if (x0 == 0) return 1;
    size_t x1 = (x0 + n / x0) / 2;
    while (x1 < x0) {
        x0 = x1;
        x1 = (x0 + n / x0) / 2;
    }
    return x0;
}

static inline int64_t paper_wma_at(const int64_t *prices, size_t idx, size_t period) {
    if (idx + 1 < period || period == 0) return 0;
    int64_t sum = 0;
    size_t weight_sum = period * (period + 1) / 2;
    for (size_t i = 0; i < period; ++i) {
        size_t weight = period - i;
        sum += prices[idx - i] * (int64_t)weight;
    }
    return sum / (int64_t)weight_sum;
}

/* HMA = WMA(2 * WMA(n/2) - WMA(n), sqrt(n)) */
static inline int paper_calc_hma(const int64_t *prices, size_t len, size_t period, int64_t *out) {
    if (!prices || !out || period < 2 || len < period) return -1;
    size_t half_p = period / 2;
    size_t sqrt_p = paper_isqrt(period);
    if (sqrt_p == 0) sqrt_p = 1;
    if (len < period + sqrt_p - 1) return -1;

    for (size_t i = period - 1; i < len; ++i) {
        int64_t wma_half = paper_wma_at(prices, i, half_p);
        int64_t wma_full = paper_wma_at(prices, i, period);
        out[i] = 2 * wma_half - wma_full;
    }

    for (size_t i = period + sqrt_p - 2; i < len; ++i) {
        out[i] = paper_wma_at(out, i, sqrt_p);
    }

    return 0;
}

#endif /* CIOS_KERNEL_PAPER_HMA_H */
