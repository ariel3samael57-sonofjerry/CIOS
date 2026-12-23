/* SPDX-License-Identifier: MIT */
/* Paper Kraken: regime-aware stop-loss using ADX */
#include <stdint.h>
#include <stddef.h>

#define ADX_PERIOD 14
#define ADX_HIGH_THRESHOLD 25
#define ADX_LOW_THRESHOLD 20
#define VOL_MULT_HIGH 2.0
#define VOL_MULT_NORMAL 1.0
#define VOL_MULT_LOW 0.75

typedef struct {
    double high[ADX_PERIOD];
    double low[ADX_PERIOD];
    double close[ADX_PERIOD];
    size_t idx;
    size_t count;
    double prev_plus_dm;
    double prev_minus_dm;
    double prev_tr;
    double adx;
} adx_ctx_t;

static double max3(double a, double b, double c) {
    double m = a > b ? a : b;
    return m > c ? m : c;
}

static double min3(double a, double b, double c) {
    double m = a < b ? a : b;
    return m < c ? m : c;
}

void adx_init(adx_ctx_t *ctx) {
    ctx->idx = 0;
    ctx->count = 0;
    ctx->prev_plus_dm = 0.0;
    ctx->prev_minus_dm = 0.0;
    ctx->prev_tr = 0.0;
    ctx->adx = 0.0;
}

void adx_update(adx_ctx_t *ctx, double high, double low, double close) {
    ctx->high[ctx->idx] = high;
    ctx->low[ctx->idx] = low;
    ctx->close[ctx->idx] = close;

    if (ctx->count == 0) {
        ctx->count = 1;
        ctx->idx = (ctx->idx + 1) % ADX_PERIOD;
        return;
    }

    size_t prev = (ctx->idx + ADX_PERIOD - 1) % ADX_PERIOD;
    double up_move = high - ctx->high[prev];
    double down_move = ctx->low[prev] - low;

    double plus_dm = (up_move > down_move && up_move > 0) ? up_move : 0.0;
    double minus_dm = (down_move > up_move && down_move > 0) ? down_move : 0.0;

    double tr = max3(high - low,
                     high > ctx->close[prev] ? high - ctx->close[prev] : ctx->close[prev] - high,
                     low > ctx->close[prev] ? low - ctx->close[prev] : ctx->close[prev] - low);

    if (ctx->count < ADX_PERIOD) {
        ctx->prev_plus_dm += plus_dm;
        ctx->prev_minus_dm += minus_dm;
        ctx->prev_tr += tr;
        ctx->count++;
    } else {
        ctx->prev_plus_dm = ctx->prev_plus_dm * (ADX_PERIOD - 1) / ADX_PERIOD + plus_dm;
        ctx->prev_minus_dm = ctx->prev_minus_dm * (ADX_PERIOD - 1) / ADX_PERIOD + minus_dm;
        ctx->prev_tr = ctx->prev_tr * (ADX_PERIOD - 1) / ADX_PERIOD + tr;
    }

    if (ctx->count >= ADX_PERIOD && ctx->prev_tr > 0) {
        double plus_di = 100.0 * ctx->prev_plus_dm / ctx->prev_tr;
        double minus_di = 100.0 * ctx->prev_minus_dm / ctx->prev_tr;
        double dx = 100.0 * (plus_di > minus_di ? plus_di - minus_di : minus_di - plus_di) / (plus_di + minus_di);
        ctx->adx = (ctx->adx * (ADX_PERIOD - 1) + dx) / ADX_PERIOD;
    }

    ctx->idx = (ctx->idx + 1) % ADX_PERIOD;
}

double adx_value(const adx_ctx_t *ctx) {
    return ctx->adx;
}

double regime_stop_multiplier(const adx_ctx_t *ctx) {
    double adx = ctx->adx;
    if (adx >= ADX_HIGH_THRESHOLD) return VOL_MULT_HIGH;
    if (adx <= ADX_LOW_THRESHOLD) return VOL_MULT_LOW;
    return VOL_MULT_NORMAL;
}

double compute_stop_loss(double entry_price, double atr, double multiplier, int is_long) {
    double distance = atr * multiplier;
    return is_long ? entry_price - distance : entry_price + distance;
}
