#include <stdint.h>
static inline int keltner_filter(uint64_t atr, uint64_t ema, uint64_t price, uint64_t mult) {
    uint64_t upper = ema + (atr * mult);
    uint64_t lower = ema - (atr * mult);
    if (price > upper || price < lower) return 0;
    return 1;
}
