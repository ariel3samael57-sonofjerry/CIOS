#include <stdint.h>
#include <stddef.h>

typedef struct {
    double ema;
    double atr;
    double prev_close;
    uint32_t period;
    double multiplier;
    uint32_t initialized;
} keltner_ctx_t;

static double keltner_ema_update(double ema, double value, uint32_t period)
{
    double alpha = 2.0 / (period + 1.0);
    return ema + alpha * (value - ema);
}

static double keltner_atr_update(double atr, double high, double low, double prev_close, uint32_t period)
{
    double tr1 = high - low;
    double tr2 = high > prev_close ? high - prev_close : prev_close - high;
    double tr3 = low > prev_close ? low - prev_close : prev_close - low;
    double tr = tr1 > tr2 ? (tr1 > tr3 ? tr1 : tr3) : (tr2 > tr3 ? tr2 : tr3);
    double alpha = 1.0 / period;
    return atr + alpha * (tr - atr);
}

void keltner_init(kelner_ctx_t *ctx, uint32_t period, double multiplier)
{
    ctx->period = period;
    ctx->multiplier = multiplier;
    ctx->ema = 0.0;
    ctx->atr = 0.0;
    ctx->prev_close = 0.0;
    ctx->initialized = 0;
}

typedef enum {
    KELTNER_NONE = 0,
    KELTNER_LONG_BREAKOUT = 1,
    KELTNER_SHORT_BREAKOUT = 2
} keltner_signal_t;

keltner_signal_t keltner_update(kelner_ctx_t *ctx, double high, double low, double close)
{
    keltner_signal_t signal = KELTNER_NONE;

    if (!ctx->initialized) {
        ctx->ema = close;
        ctx->atr = high - low;
        ctx->prev_close = close;
        ctx->initialized = 1;
        return KELTNER_NONE;
    }

    double upper = ctx->ema + ctx->multiplier * ctx->atr;
    double lower = ctx->ema - ctx->multiplier * ctx->atr;

    if (close > upper) {
        signal = KELTNER_LONG_BREAKOUT;
    } else if (close < lower) {
        signal = KELTNER_SHORT_BREAKOUT;
    }

    ctx->ema = keltner_ema_update(ctx->ema, close, ctx->period);
    ctx->atr = keltner_atr_update(ctx->atr, high, low, ctx->prev_close, ctx->period);
    ctx->prev_close = close;

    return signal;
}

void keltner_get_bands(const keltner_ctx_t *ctx, double *upper, double *middle, double *lower)
{
    if (upper) *upper = ctx->ema + ctx->multiplier * ctx->atr;
    if (middle) *middle = ctx->ema;
    if (lower) *lower = ctx->ema - ctx->multiplier * ctx->atr;
}
