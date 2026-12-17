#include "fitness.h"

static double ema_align(int tf[], double closes[], size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        double e = ema(closes, n, tf[i]);
        s += (e > closes[n-1]) ? 1.0 : -1.0;
    }
    return s / n;
}

double fitness_ema_multi(const struct bar *bars, size_t len) {
    if (len < 50) return 0.0;
    int tfs[3] = {9, 21, 55};
    double closes[256];
    for (size_t i = 0; i < len && i < 256; i++) closes[i] = bars[i].close;
    return ema_align(tfs, closes, 3);
}
