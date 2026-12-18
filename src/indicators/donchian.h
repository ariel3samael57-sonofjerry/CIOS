#ifndef CIOS_INDICATORS_DONCHIAN_H
#define CIOS_INDICATORS_DONCHIAN_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t timestamp;
    int64_t high;
    int64_t low;
    int64_t close;
} cios_ohlc_t;

typedef struct {
    int64_t upper;
    int64_t lower;
    int64_t middle;
} cios_donchian_t;

typedef struct {
    cios_donchian_t channel;
    bool breakout_up;
    bool breakout_down;
} cios_donchian_signal_t;

typedef struct {
    size_t period;
    size_t count;
    size_t head;
    int64_t *highs;
    int64_t *lows;
} cios_donchian_ctx_t;

static inline void cios_donchian_init(cios_donchian_ctx_t *ctx, size_t period, int64_t *highs, int64_t *lows) {
    ctx->period = period;
    ctx->count = 0;
    ctx->head = 0;
    ctx->highs = highs;
    ctx->lows = lows;
}

static inline cios_donchian_signal_t cios_donchian_update(cios_donchian_ctx_t *ctx, const cios_ohlc_t *bar) {
    cios_donchian_signal_t sig = {0};

    ctx->highs[ctx->head] = bar->high;
    ctx->lows[ctx->head] = bar->low;
    ctx->head = (ctx->head + 1) % ctx->period;
    if (ctx->count < ctx->period) ctx->count++;

    if (ctx->count < ctx->period) {
        return sig;
    }

    int64_t highest = ctx->highs[0];
    int64_t lowest = ctx->lows[0];
    for (size_t i = 1; i < ctx->period; i++) {
        if (ctx->highs[i] > highest) highest = ctx->highs[i];
        if (ctx->lows[i] < lowest) lowest = ctx->lows[i];
    }

    sig.channel.upper = highest;
    sig.channel.lower = lowest;
    sig.channel.middle = (highest + lowest) / 2;

    sig.breakout_up = bar->close > highest;
    sig.breakout_down = bar->close < lowest;

    return sig;
}

static inline cios_donchian_signal_t cios_donchian_compute(const cios_ohlc_t *bars, size_t n, size_t period) {
    cios_donchian_signal_t sig = {0};
    if (n < period) return sig;

    int64_t highest = bars[n - period].high;
    int64_t lowest = bars[n - period].low;
    for (size_t i = n - period + 1; i < n; i++) {
        if (bars[i].high > highest) highest = bars[i].high;
        if (bars[i].low < lowest) lowest = bars[i].low;
    }

    sig.channel.upper = highest;
    sig.channel.lower = lowest;
    sig.channel.middle = (highest + lowest) / 2;
    sig.breakout_up = bars[n - 1].close > highest;
    sig.breakout_down = bars[n - 1].close < lowest;

    return sig;
}

#endif

