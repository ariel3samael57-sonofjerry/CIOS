#include <stdint.h>
#include <stddef.h>

#define ATR_PERIOD 14
#define BASE_RISK_BPS 100
#define MIN_POSITION 1
#define MAX_POSITION 1000000

typedef struct {
    uint64_t high[ATR_PERIOD];
    uint64_t low[ATR_PERIOD];
    uint64_t close[ATR_PERIOD];
    size_t idx;
    int filled;
} atr_ctx_t;

static uint64_t atr_update(atr_ctx_t *ctx, uint64_t high, uint64_t low, uint64_t close)
{
    size_t i = ctx->idx % ATR_PERIOD;
    ctx->high[i] = high;
    ctx->low[i] = low;
    ctx->close[i] = close;
    ctx->idx++;
    if (ctx->idx >= ATR_PERIOD) ctx->filled = 1;
    if (!ctx->filled) return 0;

    uint64_t sum_tr = 0;
    for (size_t j = 1; j < ATR_PERIOD; j++) {
        size_t cur = (ctx->idx - j) % ATR_PERIOD;
        size_t prev = (ctx->idx - j - 1) % ATR_PERIOD;
        uint64_t tr1 = ctx->high[cur] > ctx->low[cur] ? ctx->high[cur] - ctx->low[cur] : 0;
        uint64_t tr2 = ctx->high[cur] > ctx->close[prev] ? ctx->high[cur] - ctx->close[prev] : 0;
        uint64_t tr3 = ctx->close[prev] > ctx->low[cur] ? ctx->close[prev] - ctx->low[cur] : 0;
        uint64_t tr = tr1 > tr2 ? (tr1 > tr3 ? tr1 : tr3) : (tr2 > tr3 ? tr2 : tr3);
        sum_tr += tr;
    }
    return sum_tr / (ATR_PERIOD - 1);
}

uint64_t kraken_position_size(atr_ctx_t *ctx, uint64_t high, uint64_t low, uint64_t close,
                              uint64_t equity, uint64_t price)
{
    uint64_t atr = atr_update(ctx, high, low, close);
    if (atr == 0 || price == 0) return 0;

    uint64_t risk_amount = (equity * BASE_RISK_BPS) / 10000;
    uint64_t vol_adj = (risk_amount * 10000) / atr;
    uint64_t position = vol_adj / price;

    if (position < MIN_POSITION) position = MIN_POSITION;
    if (position > MAX_POSITION) position = MAX_POSITION;
    return position;
}
