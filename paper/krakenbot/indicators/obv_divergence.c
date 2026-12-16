#include "krakenbot/indicators.h"

int obv_divergence_scan(const double *closes, const double *volumes, size_t n, double *score) {
    if (n < 3 || !closes || !volumes || !score) return -1;
    double obv = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (closes[i] > closes[i-1]) obv += volumes[i];
        else if (closes[i] < closes[i-1]) obv -= volumes[i];
    }
    double price_slope = (closes[n-1] - closes[n-3]) / 2.0;
    double obv_slope = obv / (double)n;
    *score = (price_slope * obv_slope < 0.0) ? 1.0 : 0.0;
    return 0;
}
