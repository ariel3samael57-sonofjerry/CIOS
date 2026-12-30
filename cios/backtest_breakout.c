#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double high;
    double low;
    double close;
} CiosBar;

typedef struct {
    int64_t lookback;
    double threshold;
} CiosBreakoutConfig;

typedef struct {
    bool long_signal;
    bool short_signal;
} CiosBreakoutResult;

CiosBreakoutResult cios_breakout_scan(const CiosBar *bars, int64_t n, const CiosBreakoutConfig *cfg) {
    CiosBreakoutResult res = {false, false};
    if (!bars || n <= cfg->lookback || !cfg) return res;

    double max_high = 0.0;
    double min_low = 1e18;
    int64_t start = n - cfg->lookback - 1;
    for (int64_t i = start; i < n - 1; i++) {
        if (bars[i].high > max_high) max_high = bars[i].high;
        if (bars[i].low < min_low) min_low = bars[i].low;
    }

    double last_close = bars[n - 1].close;
    if (last_close > max_high * (1.0 + cfg->threshold)) {
        res.long_signal = true;
    }
    if (last_close < min_low * (1.0 - cfg->threshold)) {
        res.short_signal = true;
    }
    return res;
}

int cios_breakout_test(void) {
    CiosBar bars[5] = {{10, 9, 9.5}, {11, 10, 10.5}, {12, 11, 11.5}, {13, 12, 12.5}, {15, 14, 14.5}};
    CiosBreakoutConfig cfg = {3, 0.01};
    CiosBreakoutResult r = cios_breakout_scan(bars, 5, &cfg);
    if (!r.long_signal || r.short_signal) return 1;
    return 0;
}
