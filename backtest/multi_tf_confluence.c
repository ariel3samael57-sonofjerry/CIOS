/* CIOS multi-timeframe confluence backtest for paper strategies */
/* freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>

#define MAX_TIMEFRAMES 8
#define MAX_STRATEGIES 16
#define MAX_CANDLES 10000

typedef struct {
    uint64_t timestamp;
    uint64_t open;
    uint64_t high;
    uint64_t low;
    uint64_t close;
    uint64_t volume;
} candle_t;

typedef struct {
    const char *name;
    int (*init)(void *ctx);
    int (*on_candle)(void *ctx, const candle_t *c, int tf_idx);
    void (*fini)(void *ctx);
    void *ctx;
} strategy_t;

typedef struct {
    candle_t data[MAX_CANDLES];
    size_t count;
} timeframe_t;

typedef struct {
    timeframe_t tfs[MAX_TIMEFRAMES];
    int tf_count;
    strategy_t strategies[MAX_STRATEGIES];
    int strategy_count;
    uint64_t equity;
    uint64_t peak_equity;
    int64_t max_drawdown;
} backtest_t;

static int align_candles(const timeframe_t *higher, const timeframe_t *lower,
                         size_t *h_idx, size_t *l_idx, uint64_t target_ts)
{
    while (*h_idx < higher->count && higher->data[*h_idx].timestamp <= target_ts)
        (*h_idx)++;
    while (*l_idx < lower->count && lower->data[*l_idx].timestamp <= target_ts)
        (*l_idx)++;
    return (*h_idx > 0 && *l_idx > 0) ? 0 : -1;
}

static int confluence_check(const backtest_t *bt, size_t base_idx, int *tf_aligned)
{
    const timeframe_t *base = &bt->tfs[0];
    if (base_idx >= base->count)
        return 0;

    uint64_t ts = base->data[base_idx].timestamp;
    int aligned = 1;

    for (int i = 1; i < bt->tf_count; i++) {
        const timeframe_t *tf = &bt->tfs[i];
        size_t idx = 0;
        while (idx < tf->count && tf->data[idx].timestamp < ts)
            idx++;
        if (idx == 0 || idx >= tf->count || tf->data[idx].timestamp != ts) {
            aligned = 0;
            break;
        }
        tf_aligned[i] = (int)idx;
    }
    tf_aligned[0] = (int)base_idx;
    return aligned;
}

static void update_equity(backtest_t *bt, int64_t pnl)
{
    bt->equity += (uint64_t)pnl;
    if (bt->equity > bt->peak_equity)
        bt->peak_equity = bt->equity;
    int64_t dd = (int64_t)bt->peak_equity - (int64_t)bt->equity;
    if (dd > bt->max_drawdown)
        bt->max_drawdown = dd;
}

int backtest_run(backtest_t *bt)
{
    if (bt->tf_count == 0 || bt->strategy_count == 0)
        return -1;

    for (int s = 0; s < bt->strategy_count; s++) {
        if (bt->strategies[s].init)
            bt->strategies[s].init(bt->strategies[s].ctx);
    }

    int tf_aligned[MAX_TIMEFRAMES];
    const timeframe_t *base = &bt->tfs[0];

    for (size_t i = 0; i < base->count; i++) {
        if (!confluence_check(bt, i, tf_aligned))
            continue;

        for (int s = 0; s < bt->strategy_count; s++) {
            strategy_t *st = &bt->strategies[s];
            if (!st->on_candle)
                continue;

            for (int tf = 0; tf < bt->tf_count; tf++) {
                const candle_t *c = &bt->tfs[tf].data[tf_aligned[tf]];
                st->on_candle(st->ctx, c, tf);
            }
        }
    }

    for (int s = 0; s < bt->strategy_count; s++) {
        if (bt->strategies[s].fini)
            bt->strategies[s].fini(bt->strategies[s].ctx);
    }

    return 0;
}

void backtest_reset(backtest_t *bt, uint64_t starting_equity)
{
    bt->equity = starting_equity;
    bt->peak_equity = starting_equity;
    bt->max_drawdown = 0;
}

uint64_t backtest_equity(const backtest_t *bt)
{
    return bt->equity;
}

int64_t backtest_max_drawdown(const backtest_t *bt)
{
    return bt->max_drawdown;
}
