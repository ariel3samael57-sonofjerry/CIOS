#include <assert.h>
static double slippage(double price, double vol) { return price * 0.001 * vol; }
int main(void) {
    assert(slippage(100.0, 10.0) == 1.0);
    assert(slippage(50.0, 0.0) == 0.0);
    return 0;
}
