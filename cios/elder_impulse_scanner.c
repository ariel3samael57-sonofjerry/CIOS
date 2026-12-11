#include "cios.h"

int elder_impulse_scan(uint64_t *bars, size_t n) {
    if (!bars || n < 3) return 0;
    int bull = (bars[n-1] > bars[n-2]) && (bars[n-2] > bars[n-3]);
    int bear = (bars[n-1] < bars[n-2]) && (bars[n-2] < bars[n-3]);
    return bull ? 1 : (bear ? -1 : 0);
}
