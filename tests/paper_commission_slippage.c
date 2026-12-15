#include <assert.h>

static double paper_commission(double notional, double rate) {
    return notional * rate;
}

static double paper_slippage(double price, double impact) {
    return price * (1.0 + impact);
}

int main(void) {
    assert(paper_commission(1000.0, 0.001) == 1.0);
    assert(paper_slippage(100.0, 0.01) == 101.0);
    return 0;
}
