#include <stdint.h>

/* paper-only VWAP filter for strategy gating */
static inline int vwap_filter(double price, double vol, double *sum_pv, double *sum_v) {
    if (vol <= 0.0) return 0;
    *sum_pv += price * vol;
    *sum_v += vol;
    double vwap = *sum_v > 0.0 ? *sum_pv / *sum_v : price;
    return price > vwap ? 1 : 0;
}
