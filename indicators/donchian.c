/* Donchian Channel Breakout Detector - Paper Indicator Suite */
/* Freestanding C11, no libc */

#include "donchian.h"
#include <stddef.h>
#include <stdint.h>

struct donchian_ctx {
    uint32_t period;
    uint32_t count;
    uint32_t head;
    int64_t *highs;
    int64_t *lows;
    int64_t upper;
    int64_t lower;
    int64_t middle;
};

donchian_ctx_t *donchian_create(uint32_t period)
{
    if (period < 2)
        return NULL;

    donchian_ctx_t *ctx = (donchian_ctx_t *)cios_alloc(sizeof(donchian_ctx_t));
    if (!ctx)
        return NULL;

    ctx->highs = (int64_t *)cios_alloc(period * sizeof(int64_t));
    ctx->lows = (int64_t *)cios_alloc(period * sizeof(int64_t));
    if (!ctx->highs || !ctx->lows) {
        cios_free(ctx->highs);
        cios_free(ctx->lows);
        cios_free(ctx);
        return NULL;
    }

    ctx->period = period;
    ctx->count = 0;
    ctx->head = 0;
    ctx->upper = 0;
    ctx->lower = 0;
    ctx->middle = 0;
    return ctx;
}

void donchian_destroy(donchian_ctx_t *ctx)
{
    if (!ctx)
        return;
    cios_free(ctx->highs);
    cios_free(ctx->lows);
    cios_free(ctx);
}

int donchian_update(donchian_ctx_t *ctx, int64_t high, int64_t low)
{
    if (!ctx)
        return -1;

    ctx->highs[ctx->head] = high;
    ctx->lows[ctx->head] = low;
    ctx->head = (ctx->head + 1) % ctx->period;
    if (ctx->count < ctx->period)
        ctx->count++;

    if (ctx->count < ctx->period)
        return 0;

    int64_t max_high = ctx->highs[0];
    int64_t min_low = ctx->lows[0];
    for (uint32_t i = 1; i < ctx->period; i++) {
        if (ctx->highs[i] > max_high)
            max_high = ctx->highs[i];
        if (ctx->lows[i] < min_low)
            min_low = ctx->lows[i];
    }

    ctx->upper = max_high;
    ctx->lower = min_low;
    ctx->middle = (max_high + min_low) / 2;
    return 1;
}

int donchian_breakout_up(const donchian_ctx_t *ctx, int64_t close)
{
    if (!ctx || ctx->count < ctx->period)
        return 0;
    return close > ctx->upper;
}

int donchian_breakout_down(const donchian_ctx_t *ctx, int64_t close)
{
    if (!ctx || ctx->count < ctx->period)
        return 0;
    return close < ctx->lower;
}

int64_t donchian_upper(const donchian_ctx_t *ctx)
{
    return ctx ? ctx->upper : 0;
}

int64_t donchian_lower(const donchian_ctx_t *ctx)
{
    return ctx ? ctx->lower : 0;
}

int64_t donchian_middle(const donchian_ctx_t *ctx)
{
    return ctx ? ctx->middle : 0;
}

uint32_t donchian_period(const donchian_ctx_t *ctx)
{
    return ctx ? ctx->period : 0;
}

uint32_t donchian_ready(const donchian_ctx_t *ctx)
{
    return ctx && ctx->count >= ctx->period;
}
#include <stddef.h>

void donchian_channel(const double *high, const double *low, size_t len, size_t period,
                      double *upper, double *lower, double *middle) {
    if (len < period || period == 0) return;
    for (size_t i = period - 1; i < len; ++i) {
        double max_h = high[i];
        double min_l = low[i];
        for (size_t j = 0; j < period; ++j) {
            if (high[i - j] > max_h) max_h = high[i - j];
            if (low[i - j] < min_l) min_l = low[i - j];
        }
        upper[i] = max_h;
        lower[i] = min_l;
        middle[i] = (max_h + min_l) * 0.5;
    }
}

void donchian(const double *high, const double *low, size_t n,
              double *upper, double *lower, double *mid, size_t len) {
    if (!high || !low || !upper || !lower || !mid || n == 0 || len < n)
        return;
    for (size_t i = 0; i < len; ++i) {
        if (i < n - 1) {
            upper[i] = lower[i] = mid[i] = 0.0;
            continue;
        }
        double hi = high[i];
        double lo = low[i];
        for (size_t j = 1; j < n; ++j) {
            if (high[i - j] > hi) hi = high[i - j];
            if (low[i - j] < lo) lo = low[i - j];
        }
        upper[i] = hi;
        lower[i] = lo;
        mid[i] = (hi + lo) * 0.5;
    }
}
int donchian_breakout(const int *high, const int *low, int n, int close) {
  int hh = high[0], ll = low[0];
  for (int i = 1; i < n; i++) { if (high[i] > hh) hh = high[i]; if (low[i] < ll) ll = low[i]; }
  if (close > hh) return 1; if (close < ll) return -1; return 0;
}
