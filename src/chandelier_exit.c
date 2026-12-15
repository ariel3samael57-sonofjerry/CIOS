#include <stdint.h>

static inline int64_t chandelier_exit_long(int64_t hh, int64_t atr, int64_t mult) {
    return hh - atr * mult;
}

static inline int64_t chandelier_exit_short(int64_t ll, int64_t atr, int64_t mult) {
    return ll + atr * mult;
}

int paper_trailing_stop(int64_t price, int64_t hh, int64_t ll, int64_t atr, int64_t mult, int is_long) {
    int64_t stop = is_long ? chandelier_exit_long(hh, atr, mult)
                           : chandelier_exit_short(ll, atr, mult);
    if (is_long && price <= stop) return 1;
    if (!is_long && price >= stop) return 1;
    return 0;
}
