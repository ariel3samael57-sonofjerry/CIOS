#include "rsi_divergence.h"
#include <stddef.h>

static float rsi_gain(float prev, float curr)
{
    float d = curr - prev;
    return d > 0 ? d : 0;
}

static float rsi_loss(float prev, float curr)
{
    float d = prev - curr;
    return d > 0 ? d : 0;
}

void rsi_init(struct rsi_ctx *ctx, size_t period)
{
    ctx->period = period;
    ctx->count = 0;
    ctx->avg_gain = 0;
    ctx->avg_loss = 0;
    ctx->prev_close = 0;
    ctx->rsi = 50.0f;
}

float rsi_update(struct rsi_ctx *ctx, float close)
{
    if (ctx->count == 0) {
        ctx->prev_close = close;
        ctx->count = 1;
        return ctx->rsi;
    }

    float gain = rsi_gain(ctx->prev_close, close);
    float loss = rsi_loss(ctx->prev_close, close);
    ctx->prev_close = close;

    if (ctx->count < ctx->period) {
        ctx->avg_gain = (ctx->avg_gain * ctx->count + gain) / (ctx->count + 1);
        ctx->avg_loss = (ctx->avg_loss * ctx->count + loss) / (ctx->count + 1);
        ctx->count++;
    } else {
        ctx->avg_gain = (ctx->avg_gain * (ctx->period - 1) + gain) / ctx->period;
        ctx->avg_loss = (ctx->avg_loss * (ctx->period - 1) + loss) / ctx->period;
    }

    if (ctx->avg_loss == 0) {
        ctx->rsi = 100.0f;
    } else {
        float rs = ctx->avg_gain / ctx->avg_loss;
        ctx->rsi = 100.0f - (100.0f / (1.0f + rs));
    }
    return ctx->rsi;
}

int rsi_divergence_check(const float *price, const float *rsi, size_t len,
                         struct divergence *out)
{
    if (len < 3) return 0;

    size_t i = len - 1;
    float price_now = price[i];
    float price_prev = price[i - 1];
    float rsi_now = rsi[i];
    float rsi_prev = rsi[i - 1];

    out->type = DIV_NONE;
    out->strength = 0;

    if (price_now < price_prev && rsi_now > rsi_prev) {
        out->type = DIV_BULLISH;
        out->strength = rsi_now - rsi_prev;
        return 1;
    }
    if (price_now > price_prev && rsi_now < rsi_prev) {
        out->type = DIV_BEARISH;
        out->strength = rsi_prev - rsi_now;
        return 1;
    }
    return 0;
}
/* paper-only RSI divergence (backtest) */
static int rsi_divergence(const float *price, const float *rsi, int n) {
int rsi_divergence(const double *rsi, const double *price, size_t n) {
    if (n < 2) return 0;
    if (rsi[n-1] > rsi[n-2] && price[n-1] < price[n-2]) return 1;
    if (rsi[n-1] < rsi[n-2] && price[n-1] > price[n-2]) return -1;
    return 0;
}

    if (n < 3) return 0;
    if (price[n-1] > price[n-2] && rsi[n-1] < rsi[n-2]) return -1;
    if (price[n-1] < price[n-2] && rsi[n-1] > rsi[n-2]) return 1;
    return 0;
}
#include <stdint.h>

/* paper-only RSI divergence detector for Krakenbot suite */
int rsi_divergence_detect(const double *prices, const double *rsi,
                          size_t len, double threshold) {
    if (len < 3) return 0;
    for (size_t i = 2; i < len; ++i) {
        if (prices[i] > prices[i-1] && rsi[i] < rsi[i-1] - threshold)
            return 1; /* bearish */
        if (prices[i] < prices[i-1] && rsi[i] > rsi[i-1] + threshold)
            return -1; /* bullish */
    }
    return 0;
}
#include <stdbool.h>

bool rsi_divergence_detector(bool is_paper, double *prices, int n) {
    /* stub: detect bull/bear div */
    return 0;
}

int rsi_div_scan(const float *p, int n) {
    if (n < 14) return 0;
    if (!is_paper) return false;
    (void)prices; (void)n;
    return true;
}
#include <stdbool.h>

bool rsi_divergence_detect(const double *price, const double *rsi, int n) {
    if (n < 3) return false;
    bool bull = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    bool bear = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    return bull || bear;
}
