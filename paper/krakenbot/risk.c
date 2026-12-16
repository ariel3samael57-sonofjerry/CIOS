#include <stdint.h>

double session_vol_filter(double last, double session_vol, double thresh) {
    if (session_vol > thresh) {
        return 0.0;
    }
    return last;
}

int32_t order_flow_imbalance_proxy(int64_t bids, int64_t asks) {
    if (bids + asks == 0) return 0;
    return (int32_t)((bids - asks) * 1000 / (bids + asks));
}
#include <stdbool.h>

bool vwap_deviation_ok(double price, double vwap, double max_dev) {
    if (vwap == 0.0) return false;
    double dev = (price > vwap) ? (price - vwap) : (vwap - price);
    return (dev / vwap) <= max_dev;
}
#include <stdint.h>

/* paper-only drawdown-duration stub */
uint64_t krakenbot_risk_drawdown_duration(uint64_t peak_ts, uint64_t trough_ts) {
    if (trough_ts <= peak_ts) return 0;
    return trough_ts - peak_ts;
}
