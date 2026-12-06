#include <assert.h>
static int test_slippage(void) {
    double p = 100.0, s = 0.01;
    assert(p * (1.0 - s) == 99.0);
    return 0;
}
static int test_fee(void) {
    double v = 1000.0, f = 0.002;
    assert(v * f == 2.0);
    return 0;
}
int main(void) {
    test_slippage();
    test_fee();
    return 0;
}
