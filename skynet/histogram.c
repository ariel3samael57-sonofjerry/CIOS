#include <stdint.h>

static inline int32_t skynet_hist_bin(double v, double lo, double hi, int32_t bins) {
    if (bins <= 0) return 0;
    if (v <= lo) return 0;
    if (v >= hi) return bins - 1;
    double w = hi - lo;
    if (w <= 0.0) return 0;
    int32_t b = (int32_t)((v - lo) / w * (double)bins);
    return b < 0 ? 0 : (b >= bins ? bins - 1 : b);
}
