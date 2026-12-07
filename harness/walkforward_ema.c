#include <stdint.h>

int32_t walkforward_multi_ema_backtest(const int32_t *paper_data, size_t len) {
    if (!paper_data || len < 3) return -1;
    /* multi-timeframe EMA crossover stub: paper only */
    int32_t fast = paper_data[0];
    int32_t slow = paper_data[1];
    return (fast > slow) ? 1 : 0;
}
