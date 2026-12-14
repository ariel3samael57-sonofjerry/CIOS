#include <assert.h>

static double slippage(double vol, double liq) {
    return vol / (liq + vol);
}

int main(void) {
    assert(slippage(100, 1000) < 0.1);
    assert(slippage(500, 1000) > 0.3);
    assert(slippage(10, 10000) < 0.01);
    return 0;
}
