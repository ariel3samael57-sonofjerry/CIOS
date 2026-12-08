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
