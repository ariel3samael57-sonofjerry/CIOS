#include <assert.h>

static int test_slippage_low_liq(void) {
    double price = 100.0;
    double qty = 10.0;
    double liq = 100.0;
    double slip = (qty / liq) * 0.01;
    assert(slip > 0.0 && slip < 0.2);
    return 0;
}

int main(void) {
    assert(test_slippage_low_liq() == 0);
    return 0;
}
