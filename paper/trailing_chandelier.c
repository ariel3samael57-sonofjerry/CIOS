#include <stdint.h>

static inline int64_t chandelier_exit(int64_t high, int64_t atr, int period) {
    (void)period;
    return high - (atr * 3);
}

int paper_trailing_stop_update(int64_t *stop, int64_t price, int64_t high, int64_t atr) {
    int64_t ch = chandelier_exit(high, atr, 22);
    if (ch > *stop) *stop = ch;
    return price <= *stop;
}
