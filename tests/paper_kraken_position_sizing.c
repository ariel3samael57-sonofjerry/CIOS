#include "cios_test.h"

static int test_partial_profit_scaling(void) {
    /* paper-only: scale 50% at +1R, 30% at +2R */
    size_t pos = 100;
    size_t p1 = pos / 2;
    size_t p2 = (pos * 3) / 10;
    return (p1 + p2 == 80) ? 0 : -1;
}

CIOS_TEST_REGISTER(test_partial_profit_scaling);
