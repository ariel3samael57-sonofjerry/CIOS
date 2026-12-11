#include <stdint.h>
#include <stddef.h>

/* minimal forex signal: SMA crossover stub */
int32_t sma_crossover(const int32_t *prices, size_t n, size_t short_p, size_t long_p) {
    if (n < long_p) return 0;
    int32_t sum_s = 0, sum_l = 0;
    for (size_t i = n - short_p; i < n; i++) sum_s += prices[i];
    for (size_t i = n - long_p; i < n; i++) sum_l += prices[i];
    int32_t ma_s = sum_s / (int32_t)short_p;
    int32_t ma_l = sum_l / (int32_t)long_p;
    return (ma_s > ma_l) ? 1 : (ma_s < ma_l) ? -1 : 0;
}
#include <stdint.h>
enum signal { NONE=0, BUY=1, SELL=2 };
enum signal ma_cross(uint32_t fast, uint32_t slow) { return fast>slow ? BUY : SELL; }
enum signal rsi(uint32_t v) { return v>70 ? SELL : (v<30 ? BUY : NONE); }
