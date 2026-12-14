#include <stdint.h>

typedef struct {
    int64_t tenkan;
    int64_t kijun;
    int64_t span_a;
    int64_t span_b;
} Ichimoku;

int ichimoku_breakout(const int64_t *high, const int64_t *low, const int64_t *close, size_t n, Ichimoku *out) {
    if (n < 52) return 0;
    int64_t tsum = 0, ksum = 0;
    for (size_t i = n-9; i < n; ++i) tsum += high[i] + low[i];
    for (size_t i = n-26; i < n; ++i) ksum += high[i] + low[i];
    out->tenkan = tsum / 18;
    out->kijun = ksum / 52;
    out->span_a = (out->tenkan + out->kijun) / 2;
    int64_t sb = 0;
    for (size_t i = n-52; i < n; ++i) sb += high[i] + low[i];
    out->span_b = sb / 104;
    return (close[n-1] > out->span_a && close[n-1] > out->span_b) ? 1 : 0;
}
