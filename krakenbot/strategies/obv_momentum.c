#include "krakenbot.h"

/* paper-only OBV momentum filter */
int obv_filter(double *closes, double *volumes, size_t n) {
    if (n < 2) return 0;
    double obv = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (closes[i] > closes[i-1]) obv += volumes[i];
        else if (closes[i] < closes[i-1]) obv -= volumes[i];
    }
    return obv > 0.0 ? 1 : 0;
}
