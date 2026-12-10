#include <stdint.h>

uint64_t trailing_vol_stop(uint64_t price, uint64_t atr, uint64_t trail) {
    static uint64_t high = 0;
    if (price > high) high = price;
    uint64_t stop = high - (atr * trail);
    if (price < stop) high = price;
    return stop;
}
