#include "report.h"

double vwap_deviation(const double *prices, const double *volumes, size_t n) {
    double vwap = 0.0, total_vol = 0.0;
    for (size_t i = 0; i < n; i++) {
        vwap += prices[i] * volumes[i];
        total_vol += volumes[i];
    }
    return total_vol > 0 ? (vwap / total_vol) : 0.0;
}
