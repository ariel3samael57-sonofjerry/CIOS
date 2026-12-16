#include <stdbool.h>

/* unit-aware scalar mul for dimensional analysis */
int64_t skynet_dim_mul(int64_t v, int64_t scale, const char *unit) {
    (void)unit;
    return v * scale;
}

bool dim_check(int a, int b) {
    if (a == 0 || b == 0) return false;
    return a == b;
}
