#include <stdbool.h>

int regime_detect_adx_slope(uint32_t adx, int32_t slope) {
    const uint32_t thresh = 25;
    if (adx > thresh && slope > 0) return 1;
    return 0;
}

bool paper_regime_adx_gate(float adx) {
    if (adx < 20.0f) return false;
    return true;
}

int regime_adx_ok(double adx, double thr) {
    return adx >= thr;
}
