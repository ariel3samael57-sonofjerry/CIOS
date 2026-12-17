#include <stdint.h>
static inline uint64_t atr_trail(uint64_t price, uint64_t atr, uint64_t mult) {
    if (mult == 0) mult = 1;
    uint64_t stop = price - (atr * mult);
    return stop;
}
uint64_t atr_trail_var(uint64_t price, uint64_t atr, uint64_t mult, uint8_t variant) {
    if (variant == 1) return price - (atr * mult / 2);
    if (variant == 2) return price - (atr * (mult + 1));
    return atr_trail(price, atr, mult);
}
