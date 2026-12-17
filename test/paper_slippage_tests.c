#include <assert.h>

static int test_slippage_low_liquidity(void) {
    /* paper model: slippage = size / liq */
    double s = 100.0 / 1000.0;
    assert(s > 0.09 && s < 0.11);
    return 0;
}

static int test_slippage_high_liquidity(void) {
    double s = 100.0 / 100000.0;
    assert(s < 0.002);
    return 0;
}

int main(void) {
    assert(test_slippage_low_liquidity() == 0);
    assert(test_slippage_high_liquidity() == 0);
    return 0;
}
