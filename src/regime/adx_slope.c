#include "regime.h"

int adx_slope_filter(int adx, int prev_adx) {
    int slope = adx - prev_adx;
    if (slope > 5 && adx > 25) return 1;
    if (slope < -5 && adx < 20) return -1;
    return 0;
}
#include <stdint.h>

static int adx_slope_persist(const double *adx, int len, double thresh) {
    if (len < 3) return 0;
    double s0 = adx[len-3];
    double s1 = adx[len-2];
    double s2 = adx[len-1];
    if (s2 <= s1 || s1 <= s0) return 0;
    double slope = (s2 - s0) / 2.0;
    return (slope > thresh) ? 1 : 0;
}
#include <stdint.h>

int regime_adx_slope_ok(int16_t adx, int16_t slope, int16_t thresh) {
    if (adx < 20) return 0;
    if (slope < thresh) return 0;
    return 1;
}

int adx_slope_filter(int16_t adx, int16_t prev_adx) {
    int16_t slope = adx - prev_adx;
    if (slope < 0) slope = -slope;
    return slope > 4 && adx > 20;
}
#include <stdint.h>

static inline int adx_slope_ok(const int16_t *adx, size_t n, int16_t thresh) {
    if (n < 3) return 0;
    int16_t d1 = adx[n-1] - adx[n-2];
    int16_t d2 = adx[n-2] - adx[n-3];
    return (d1 > thresh) && (d2 > 0);
}

int regime_adx_slope(const int16_t *adx_hist, size_t len) {
    if (!adx_hist || len == 0) return 0;
    return adx_slope_ok(adx_hist, len, 5);
}
int adx_slope_change(int curr, int prev) {
    if (curr > prev) return 1;
    if (curr < prev) return -1;
    return 0;
}
