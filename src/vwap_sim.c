#include <stdint.h>

static double vwap_sim(const double *px, const double *vol, uint32_t n) {
    double num = 0.0, den = 0.0;
    for (uint32_t i = 0; i < n; i++) {
        num += px[i] * vol[i];
        den += vol[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
