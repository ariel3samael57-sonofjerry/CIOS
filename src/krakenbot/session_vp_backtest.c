#include <stdint.h>
static int32_t session_vp_backtest(const uint64_t *vol, size_t n) {
    if (!vol || n < 2) return 0;
    uint64_t peak = 0; size_t idx = 0;
    for (size_t i = 0; i < n; ++i) if (vol[i] > peak) { peak = vol[i]; idx = i; }
    return (int32_t)idx;
}
