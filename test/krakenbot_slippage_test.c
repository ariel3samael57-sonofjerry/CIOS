#include <assert.h>

static double slippage(double vol, double depth) {
    return (vol > depth) ? (vol - depth) / depth : 0.0;
}

int main(void) {
    assert(slippage(100, 1000) == 0.0);
    assert(slippage(1200, 1000) > 0.19);
    assert(slippage(5000, 2000) > 1.4);
    return 0;
}
