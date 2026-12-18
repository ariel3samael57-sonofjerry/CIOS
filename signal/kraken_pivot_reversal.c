#include <stdint.h>
#include <stdbool.h>
#include <string.h>

#define KRAKEN_PIVOT_LOOKBACK 14
#define KRAKEN_CONFIRMATION_BARS 3

typedef struct {
    double high[KRAKEN_PIVOT_LOOKBACK];
    double low[KRAKEN_PIVOT_LOOKBACK];
    double close[KRAKEN_PIVOT_LOOKBACK];
    uint8_t head;
    uint8_t count;
} kraken_pivot_ctx_t;

typedef struct {
    double pivot_high;
    double pivot_low;
    bool bullish_reversal;
    bool bearish_reversal;
    uint8_t confirm_count;
} kraken_pivot_signal_t;

static inline bool kraken_is_pivot_high(const double *high, uint8_t idx, uint8_t len, uint8_t left, uint8_t right)
{
    if (idx < left || idx + right >= len) return false;
    for (uint8_t i = 1; i <= left; i++) {
        if (high[idx - i] >= high[idx]) return false;
    }
    for (uint8_t i = 1; i <= right; i++) {
        if (high[idx + i] > high[idx]) return false;
    }
    return true;
}

static inline bool kraken_is_pivot_low(const double *low, uint8_t idx, uint8_t len, uint8_t left, uint8_t right)
{
    if (idx < left || idx + right >= len) return false;
    for (uint8_t i = 1; i <= left; i++) {
        if (low[idx - i] <= low[idx]) return false;
    }
    for (uint8_t i = 1; i <= right; i++) {
        if (low[idx + i] < low[idx]) return false;
    }
    return true;
}

void kraken_pivot_init(kraken_pivot_ctx_t *ctx)
{
    memset(ctx, 0, sizeof(*ctx));
}

void kraken_pivot_update(kraken_pivot_ctx_t *ctx, double h, double l, double c)
{
    ctx->high[ctx->head] = h;
    ctx->low[ctx->head] = l;
    ctx->close[ctx->head] = c;
    ctx->head = (ctx->head + 1) % KRAKEN_PIVOT_LOOKBACK;
    if (ctx->count < KRAKEN_PIVOT_LOOKBACK) ctx->count++;
}

kraken_pivot_signal_t kraken_pivot_confirm_reversal(const kraken_pivot_ctx_t *ctx)
{
    kraken_pivot_signal_t sig = {0};
    if (ctx->count < KRAKEN_PIVOT_LOOKBACK) return sig;

    uint8_t idx = (ctx->head + KRAKEN_PIVOT_LOOKBACK - 3) % KRAKEN_PIVOT_LOOKBACK;
    const uint8_t left = 5, right = 2;

    if (kraken_is_pivot_low(ctx->low, idx, KRAKEN_PIVOT_LOOKBACK, left, right)) {
        sig.pivot_low = ctx->low[idx];
        sig.bullish_reversal = true;
        for (uint8_t i = 1; i <= KRAKEN_CONFIRMATION_BARS; i++) {
            uint8_t cidx = (idx + i) % KRAKEN_PIVOT_LOOKBACK;
            if (ctx->close[cidx] > ctx->low[idx]) sig.confirm_count++;
        }
    }

    if (kraken_is_pivot_high(ctx->high, idx, KRAKEN_PIVOT_LOOKBACK, left, right)) {
        sig.pivot_high = ctx->high[idx];
        sig.bearish_reversal = true;
        for (uint8_t i = 1; i <= KRAKEN_CONFIRMATION_BARS; i++) {
            uint8_t cidx = (idx + i) % KRAKEN_PIVOT_LOOKBACK;
            if (ctx->close[cidx] < ctx->high[idx]) sig.confirm_count++;
        }
    }

    sig.bullish_reversal &= (sig.confirm_count >= KRAKEN_CONFIRMATION_BARS);
    sig.bearish_reversal &= (sig.confirm_count >= KRAKEN_CONFIRMATION_BARS);
    return sig;
}
