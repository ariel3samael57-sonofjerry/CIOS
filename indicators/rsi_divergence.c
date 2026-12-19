#include "rsi_divergence.h"
#include <stddef.h>
#include <stdint.h>

struct rsi_div_ctx {
    float *rsi_history;
    float *price_history;
    size_t capacity;
    size_t len;
    size_t head;
    float last_rsi;
    float last_price;
};

rsi_div_ctx_t *rsi_div_create(size_t lookback)
{
    if (lookback < 2)
        return NULL;

    rsi_div_ctx_t *ctx = (rsi_div_ctx_t *)cios_alloc(sizeof(rsi_div_ctx_t));
    if (!ctx)
        return NULL;

    ctx->rsi_history = (float *)cios_alloc(lookback * sizeof(float));
    ctx->price_history = (float *)cios_alloc(lookback * sizeof(float));
    if (!ctx->rsi_history || !ctx->price_history) {
        cios_free(ctx->rsi_history);
        cios_free(ctx->price_history);
        cios_free(ctx);
        return NULL;
    }

    ctx->capacity = lookback;
    ctx->len = 0;
    ctx->head = 0;
    ctx->last_rsi = 0.0f;
    ctx->last_price = 0.0f;
    return ctx;
}

void rsi_div_destroy(rsi_div_ctx_t *ctx)
{
    if (!ctx)
        return;
    cios_free(ctx->rsi_history);
    cios_free(ctx->price_history);
    cios_free(ctx);
}

void rsi_div_push(rsi_div_ctx_t *ctx, float rsi, float price)
{
    if (!ctx)
        return;

    ctx->rsi_history[ctx->head] = rsi;
    ctx->price_history[ctx->head] = price;
    ctx->head = (ctx->head + 1) % ctx->capacity;
    if (ctx->len < ctx->capacity)
        ctx->len++;
    ctx->last_rsi = rsi;
    ctx->last_price = price;
}

int rsi_div_check_bullish(const rsi_div_ctx_t *ctx, float *out_strength)
{
    if (!ctx || ctx->len < ctx->capacity)
        return 0;

    size_t idx = ctx->head;
    float min_rsi = ctx->rsi_history[idx];
    float min_price = ctx->price_history[idx];
    size_t min_pos = 0;

    for (size_t i = 1; i < ctx->len; i++) {
        idx = (ctx->head + ctx->capacity - i) % ctx->capacity;
        if (ctx->rsi_history[idx] < min_rsi) {
            min_rsi = ctx->rsi_history[idx];
            min_price = ctx->price_history[idx];
            min_pos = i;
        }
    }

    if (min_pos == 0 || min_pos == ctx->len - 1)
        return 0;

    if (ctx->last_price < min_price && ctx->last_rsi > min_rsi) {
        if (out_strength)
            *out_strength = (ctx->last_rsi - min_rsi) / (100.0f - min_rsi);
        return 1;
    }
    return 0;
}

int rsi_div_check_bearish(const rsi_div_ctx_t *ctx, float *out_strength)
{
    if (!ctx || ctx->len < ctx->capacity)
        return 0;

    size_t idx = ctx->head;
    float max_rsi = ctx->rsi_history[idx];
    float max_price = ctx->price_history[idx];
    size_t max_pos = 0;

    for (size_t i = 1; i < ctx->len; i++) {
        idx = (ctx->head + ctx->capacity - i) % ctx->capacity;
        if (ctx->rsi_history[idx] > max_rsi) {
            max_rsi = ctx->rsi_history[idx];
            max_price = ctx->price_history[idx];
            max_pos = i;
        }
    }

    if (max_pos == 0 || max_pos == ctx->len - 1)
        return 0;

    if (ctx->last_price > max_price && ctx->last_rsi < max_rsi) {
        if (out_strength)
            *out_strength = (max_rsi - ctx->last_rsi) / max_rsi;
        return 1;
    }
    return 0;
}

float rsi_div_last_rsi(const rsi_div_ctx_t *ctx)
{
    return ctx ? ctx->last_rsi : 0.0f;
}

float rsi_div_last_price(const rsi_div_ctx_t *ctx)
{
    return ctx ? ctx->last_price : 0.0f;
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
