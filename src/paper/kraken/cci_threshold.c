#include <stdint.h>

static int32_t cci_threshold(int32_t tp, int32_t sma_tp, int32_t md) {
    if (md == 0) return 0;
    int32_t cci = (tp - sma_tp) / (md / 100);
    if (cci > 100 || cci < -100) return 1;
    return 0;
}
