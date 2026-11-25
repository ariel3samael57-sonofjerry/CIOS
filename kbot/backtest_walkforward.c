#include <stdint.h>
#include <stddef.h>

/*
 * CIOS Kernel: Walk-Forward Backtest Harness
 * Target: x86_64/aarch64/riscv64 (freestanding C11)
 * Mode: Paper/Testnet only. No live execution.
 */

typedef struct {
    double open;
    double high;
    double low;
    double close;
    uint64_t volume;
    uint64_t timestamp;
} kbot_candle_t;

typedef struct {
    const kbot_candle_t *data;
    size_t len;
    size_t train_size;
    size_t test_size;
    size_t step_size;
    double initial_capital;
    double current_capital;
    double total_return;
    int success;
} kbot_backtest_ctx_t;

/*
 * Strategy callback signature.
 * Returns position size (-1.0 to 1.0) or 0.0 for flat.
 * Must not perform I/O or allocate memory.
 */
typedef double (*kbot_strategy_fn)(const kbot_candle_t *window, size_t len, void *user_data);

/*
 * Initialize backtest context.
 * Returns 0 on success, -1 on invalid parameters.
 */
int kbot_backtest_init(kbot_backtest_ctx_t *ctx,
                       const kbot_candle_t *data,
                       size_t len,
                       size_t train_size,
                       size_t test_size,
                       size_t step_size,
                       double initial_capital) {
    if (!ctx || !data || len == 0) return -1;
    if (train_size == 0 || test_size == 0 || step_size == 0) return -1;
    if (train_size + test_size > len) return -1;
    if (initial_capital <= 0.0) return -1;

    ctx->data = data;
    ctx->len = len;
    ctx->train_size = train_size;
    ctx->test_size = test_size;
    ctx->step_size = step_size;
    ctx->initial_capital = initial_capital;
    ctx->current_capital = initial_capital;
    ctx->total_return = 0.0;
    ctx->success = 0;
    return 0;
}

/*
 * Execute walk-forward backtest.
 * Splits data into rolling train/test windows.
 * Paper mode: simulates fills at close price, no slippage.
 */
int kbot_backtest_run(kbot_backtest_ctx_t *ctx, kbot_strategy_fn strategy, void *user_data) {
    if (!ctx || !strategy) return -1;
    if (ctx->train_size + ctx->test_size > ctx->len) return -1;

    size_t start = 0;
    int folds = 0;

    while (start + ctx->train_size + ctx->test_size <= ctx->len) {
        /* Train window: [start, start + train_size) */
        /* Test window: [start + train_size, start + train_size + test_size) */

        size_t test_start = start + ctx->train_size;
        size_t test_end = test_start + ctx->test_size;

        /* Simulate trading on test window */
        for (size_t i = test_start; i < test_end; i++) {
            /* Build window for strategy: last train_size candles ending at i-1 */
            size_t window_start = (i > ctx->train_size) ? (i - ctx->train_size) : 0;
            size_t window_len = i - window_start;

            if (window_len == 0) continue;

            double position = strategy(&ctx->data[window_start], window_len, user_data);

            /* Clamp position to [-1.0, 1.0] */
            if (position > 1.0) position = 1.0;
            if (position < -1.0) position = -1.0;

            /* Calculate PnL for this candle */
            double price_change = ctx->data[i].close - ctx->data[i].open;
            double pnl = position * price_change;

            /* Update capital (paper mode: no fees, no slippage) */
            ctx->current_capital += pnl;

            if (ctx->current_capital <= 0.0) {
                ctx->current_capital = 0.0;
                ctx->success = 0;
                return 0; /* Bankruptcy */
            }
        }

        /* Advance window */
        start += ctx->step_size;
        folds++;
    }

    if (folds == 0) return -1;

    /* Calculate total return */
    ctx->total_return = (ctx->current_capital - ctx->initial_capital) / ctx->initial_capital;
    ctx->success = (ctx->current_capital > 0.0) ? 1 : 0;

    return 0;
}

/*
 * Get backtest results.
 * Returns pointer to context or NULL if invalid.
 */
const kbot_backtest_ctx_t *kbot_backtest_get_results(const kbot_backtest_ctx_t *ctx) {
    if (!ctx) return NULL;
    return ctx;
}

/*
 * Cleanup backtest context.
 * Frees no memory (freestanding), just resets state.
 */
void kbot_backtest_cleanup(kbot_backtest_ctx_t *ctx) {
    if (!ctx) return;
    ctx->data = NULL;
    ctx->len = 0;
    ctx->train_size = 0;
    ctx->test_size = 0;
    ctx->step_size = 0;
    ctx->initial_capital = 0.0;
    ctx->current_capital = 0.0;
    ctx->total_return = 0.0;
    ctx->success = 0;
}
