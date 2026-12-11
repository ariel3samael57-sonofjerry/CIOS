#include <math.h>
static double cci(double tp, double sma, double md) {
    return (tp - sma) / (0.015 * md);
}
int cci_cross(double prev, double curr, double thr) {
    return (prev <= thr && curr > thr) || (prev >= -thr && curr < -thr);
}
// paper-only CCI for evolve (no mainnet, no keys)
#include <stdint.h>

static inline int32_t cci_paper(int32_t tp, int32_t sma, int32_t md) {
    if (md == 0) return 0;
    int64_t num = (int64_t)tp - sma;
    int64_t den = (int64_t)md * 15;
    return (int32_t)((num * 1000) / den);
}
