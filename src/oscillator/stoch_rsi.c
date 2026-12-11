#include <stdint.h>

static inline uint32_t stoch_rsi(uint32_t rsi, uint32_t min_rsi, uint32_t max_rsi) {
    if (max_rsi == min_rsi) return 5000;
    uint32_t range = max_rsi - min_rsi;
    uint32_t stoch = ((rsi - min_rsi) * 10000U) / range;
    if (stoch > 10000U) stoch = 10000U;
    return stoch;
}

uint32_t cios_paper_stoch_rsi(uint32_t *rsi_window, uint32_t len, uint32_t period) {
    if (len < period || period == 0) return 0;
    uint32_t minv = rsi_window[0];
    uint32_t maxv = rsi_window[0];
    for (uint32_t i = 1; i < period && i < len; i++) {
        if (rsi_window[i] < minv) minv = rsi_window[i];
        if (rsi_window[i] > maxv) maxv = rsi_window[i];
    }
    return stoch_rsi(rsi_window[period-1], minv, maxv);
}
