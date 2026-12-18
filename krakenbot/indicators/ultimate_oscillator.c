#include "ultimate_oscillator.h"
#include <string.h>

void uo_init(uo_ctx_t *ctx, size_t period1, size_t period2, size_t period3)
{
    ctx->period1 = period1 ? period1 : 7;
    ctx->period2 = period2 ? period2 : 14;
    ctx->period3 = period3 ? period3 : 28;
    ctx->count = 0;
    ctx->bp_sum1 = ctx->bp_sum2 = ctx->bp_sum3 = 0.0;
    ctx->tr_sum1 = ctx->tr_sum2 = ctx->tr_sum3 = 0.0;
    memset(ctx->bp_hist, 0, sizeof(ctx->bp_hist));
    memset(ctx->tr_hist, 0, sizeof(ctx->tr_hist));
    ctx->prev_close = 0.0;
    ctx->initialized = 0;
}

double uo_update(uo_ctx_t *ctx, double high, double low, double close)
{
    double bp, tr;
    size_t idx = ctx->count % UO_MAX_PERIOD;

    if (!ctx->initialized) {
        ctx->prev_close = close;
        ctx->initialized = 1;
        return 0.0;
    }

    bp = close - (low < ctx->prev_close ? low : ctx->prev_close);
    tr = high - low;
    double h_pc = high - ctx->prev_close;
    double l_pc = ctx->prev_close - low;
    if (h_pc > tr) tr = h_pc;
    if (l_pc > tr) tr = l_pc;

    if (ctx->count >= ctx->period1) {
        ctx->bp_sum1 -= ctx->bp_hist[(idx + UO_MAX_PERIOD - ctx->period1) % UO_MAX_PERIOD];
        ctx->tr_sum1 -= ctx->tr_hist[(idx + UO_MAX_PERIOD - ctx->period1) % UO_MAX_PERIOD];
    }
    if (ctx->count >= ctx->period2) {
        ctx->bp_sum2 -= ctx->bp_hist[(idx + UO_MAX_PERIOD - ctx->period2) % UO_MAX_PERIOD];
        ctx->tr_sum2 -= ctx->tr_hist[(idx + UO_MAX_PERIOD - ctx->period2) % UO_MAX_PERIOD];
    }
    if (ctx->count >= ctx->period3) {
        ctx->bp_sum3 -= ctx->bp_hist[(idx + UO_MAX_PERIOD - ctx->period3) % UO_MAX_PERIOD];
        ctx->tr_sum3 -= ctx->tr_hist[(idx + UO_MAX_PERIOD - ctx->period3) % UO_MAX_PERIOD];
    }

    ctx->bp_hist[idx] = bp;
    ctx->tr_hist[idx] = tr;
    ctx->bp_sum1 += bp;
    ctx->tr_sum1 += tr;
    ctx->bp_sum2 += bp;
    ctx->tr_sum2 += tr;
    ctx->bp_sum3 += bp;
    ctx->tr_sum3 += tr;
    ctx->count++;
    ctx->prev_close = close;

    size_t n1 = ctx->count < ctx->period1 ? ctx->count : ctx->period1;
    size_t n2 = ctx->count < ctx->period2 ? ctx->count : ctx->period2;
    size_t n3 = ctx->count < ctx->period3 ? ctx->count : ctx->period3;

    if (n1 == 0 || n2 == 0 || n3 == 0) return 0.0;

    double avg1 = ctx->bp_sum1 / ctx->tr_sum1;
    double avg2 = ctx->bp_sum2 / ctx->tr_sum2;
    double avg3 = ctx->bp_sum3 / ctx->tr_sum3;

    return 100.0 * (4.0 * avg1 + 2.0 * avg2 + 1.0 * avg3) / 7.0;
}
