#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#define RSI_PERIOD 14
#define MAX_LOOKBACK 100

typedef struct {
    double prices[MAX_LOOKBACK];
    double rsi_values[MAX_LOOKBACK];
    size_t count;
    double prev_gain;
    double prev_loss;
    bool initialized;
} rsi_divergence_t;

static double rsi_calc_gain_loss(double current, double previous, double *gain, double *loss) {
    double diff = current - previous;
    *gain = diff > 0 ? diff : 0;
    *loss = diff < 0 ? -diff : 0;
    return diff;
}

void rsi_divergence_init(rsi_divergence_t *ctx) {
    ctx->count = 0;
    ctx->prev_gain = 0;
    ctx->prev_loss = 0;
    ctx->initialized = false;
}

bool rsi_divergence_push(rsi_divergence_t *ctx, double price) {
    if (ctx->count >= MAX_LOOKBACK) {
        for (size_t i = 1; i < MAX_LOOKBACK; i++) {
            ctx->prices[i - 1] = ctx->prices[i];
            ctx->rsi_values[i - 1] = ctx->rsi_values[i];
        }
        ctx->count = MAX_LOOKBACK - 1;
    }

    ctx->prices[ctx->count] = price;

    if (ctx->count == 0) {
        ctx->count = 1;
        return false;
    }

    double gain, loss;
    rsi_calc_gain_loss(price, ctx->prices[ctx->count - 1], &gain, &loss);

    if (!ctx->initialized) {
        ctx->prev_gain = gain;
        ctx->prev_loss = loss;
        if (ctx->count >= RSI_PERIOD) {
            double avg_gain = 0, avg_loss = 0;
            for (size_t i = 1; i <= RSI_PERIOD; i++) {
                double g, l;
                rsi_calc_gain_loss(ctx->prices[i], ctx->prices[i - 1], &g, &l);
                avg_gain += g;
                avg_loss += l;
            }
            ctx->prev_gain = avg_gain / RSI_PERIOD;
            ctx->prev_loss = avg_loss / RSI_PERIOD;
            ctx->initialized = true;
        }
    } else {
        ctx->prev_gain = (ctx->prev_gain * (RSI_PERIOD - 1) + gain) / RSI_PERIOD;
        ctx->prev_loss = (ctx->prev_loss * (RSI_PERIOD - 1) + loss) / RSI_PERIOD;
    }

    double rsi = 50.0;
    if (ctx->initialized) {
        if (ctx->prev_loss == 0) {
            rsi = 100.0;
        } else {
            double rs = ctx->prev_gain / ctx->prev_loss;
            rsi = 100.0 - (100.0 / (1.0 + rs));
        }
    }
    ctx->rsi_values[ctx->count] = rsi;
    ctx->count++;

    return ctx->initialized;
}

typedef enum {
    DIV_NONE = 0,
    DIV_BULLISH = 1,
    DIV_BEARISH = 2
} divergence_type_t;

divergence_type_t rsi_divergence_check(const rsi_divergence_t *ctx, size_t lookback) {
    if (!ctx->initialized || ctx->count < lookback + 2) {
        return DIV_NONE;
    }

    size_t end = ctx->count - 1;
    size_t start = end > lookback ? end - lookback : 0;

    double price_low = ctx->prices[end];
    double price_high = ctx->prices[end];
    double rsi_low = ctx->rsi_values[end];
    double rsi_high = ctx->rsi_values[end];
    size_t price_low_idx = end;
    size_t price_high_idx = end;
    size_t rsi_low_idx = end;
    size_t rsi_high_idx = end;

    for (size_t i = start; i < end; i++) {
        if (ctx->prices[i] < price_low) {
            price_low = ctx->prices[i];
            price_low_idx = i;
        }
        if (ctx->prices[i] > price_high) {
            price_high = ctx->prices[i];
            price_high_idx = i;
        }
        if (ctx->rsi_values[i] < rsi_low) {
            rsi_low = ctx->rsi_values[i];
            rsi_low_idx = i;
        }
        if (ctx->rsi_values[i] > rsi_high) {
            rsi_high = ctx->rsi_values[i];
            rsi_high_idx = i;
        }
    }

    bool bullish = (price_low_idx == end || price_low_idx > price_high_idx) &&
                   (rsi_low_idx < rsi_high_idx) &&
                   (price_low < ctx->prices[price_high_idx]) &&
                   (rsi_low > ctx->rsi_values[rsi_high_idx]);

    bool bearish = (price_high_idx == end || price_high_idx > price_low_idx) &&
                   (rsi_high_idx < rsi_low_idx) &&
                   (price_high > ctx->prices[price_low_idx]) &&
                   (rsi_high < ctx->rsi_values[rsi_low_idx]);

    if (bullish) return DIV_BULLISH;
    if (bearish) return DIV_BEARISH;
    return DIV_NONE;
}
