#include <stdint.h>

static inline int32_t cci_eval(const int32_t *tp, const int32_t *sma, const int32_t *md, size_t n) {
    if (!n) return 0;
    int64_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        int64_t dev = tp[i] - sma[i];
        if (dev < 0) dev = -dev;
        sum += dev;
    }
    int32_t mean_dev = (int32_t)(sum / (int64_t)n);
    if (mean_dev == 0) mean_dev = 1;
    return (int32_t)(((int64_t)tp[n-1] - sma[n-1]) * 1000 / (15 * mean_dev));
}
