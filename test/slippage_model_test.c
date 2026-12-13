#include "slippage.h"
#include <assert.h>

static void test_slippage_basic(void) {
    double px = apply_slippage(100.0, 0.01, 1);
    assert(px > 100.0 && px < 102.0);
}

static void test_slippage_zero(void) {
    double px = apply_slippage(100.0, 0.0, 1);
    assert(px == 100.0);
}

int main(void) {
    test_slippage_basic();
    test_slippage_zero();
    return 0;
}
