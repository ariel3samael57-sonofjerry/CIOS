#include <stdint.h>

double vwap_deviation(double tp, double vol, double vwap) {
    if (vol <= 0.0 || vwap <= 0.0) return 0.0;
    double cum_vwap = (tp * vol) / vol;
    return (cum_vwap - vwap) / vwap;
}

int is_evolve_candidate(double dev, double thresh) {
    return (dev > thresh) || (dev < -thresh);
}
