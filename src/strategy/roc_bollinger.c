#include <stdint.h>

static inline int32_t roc_bollinger_filter(int32_t price, int32_t prev_price, int32_t sma, int32_t stddev) {
    int32_t roc = ((price - prev_price) * 10000) / (prev_price ? prev_price : 1);
    int32_t upper = sma + (stddev * 2);
    int32_t lower = sma - (stddev * 2);
    if (price > upper || price < lower) {
        return roc;
    }
    return 0;
}
