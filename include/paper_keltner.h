#ifndef CIOS_PAPER_KELTNER_H
#define CIOS_PAPER_KELTNER_H

/* Freestanding C11 Keltner Channels indicator for paper krakenbot */

typedef struct {
    long long high;
    long long low;
    long long close;
} paper_candle_t;

typedef struct {
    long long upper;
    long long middle;
    long long lower;
} keltner_channel_t;

static inline long long keltner_abs_diff(long long a, long long b) {
    return (a >= b) ? (a - b) : (b - a);
}

/* Calculate True Range given current bar and previous close */
static inline long long keltner_true_range(paper_candle_t cur, long long prev_close) {
    long long tr = cur.high - cur.low;
    long long v1 = keltner_abs_diff(cur.high, prev_close);
    long long v2 = keltner_abs_diff(cur.low, prev_close);
    if (v1 > tr) tr = v1;
    if (v2 > tr) tr = v2;
    return tr;
}

/*
 * Calculate Keltner Channels over a window of length n.
 * mult_num / mult_den specifies ATR multiplier (e.g., 2 / 1 for 2.0x ATR).
 * Values scaled in fixed-point integer (e.g. satoshis or micro-units).
 */
static inline int keltner_calc(const paper_candle_t *candles, int n,
                               long long mult_num, long long mult_den,
                               keltner_channel_t *out) {
    if (!candles || !out || n <= 1 || mult_den == 0) {
        return -1;
    }
    long long sum_close = candles[0].close;
    long long sum_tr = candles[0].high - candles[0].low;
    for (int i = 1; i < n; ++i) {
        sum_close += candles[i].close;
        sum_tr += keltner_true_range(candles[i], candles[i - 1].close);
    }
    long long sma = sum_close / n;
    long long atr = sum_tr / n;
    long long offset = (atr * mult_num) / mult_den;

    out->middle = sma;
    out->upper = sma + offset;
    out->lower = sma - offset;
    return 0;
}

#endif /* CIOS_PAPER_KELTNER_H */
