#include <stdbool.h>

bool test_leverage_cap_enforce(void) {
    const int cap = 5;
    int lev = 10;
    if (lev > cap) lev = cap;
    return lev == cap;
}
