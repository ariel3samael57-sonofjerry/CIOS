#include <stdint.h>

int64_t obv_update(int64_t prev_obv, int64_t volume, int price_delta) {
    if (price_delta > 0) return prev_obv + volume;
    if (price_delta < 0) return prev_obv - volume;
    return prev_obv;
}

int obv_filter(int64_t obv, int64_t threshold) {
    return obv >= threshold;
}
