#include <assert.h>

static int simulate_slippage(int price, int vol) {
    return price - (vol / 100);
}

int main(void) {
    int base = 1000;
    int low = simulate_slippage(base, 50);
    int high = simulate_slippage(base, 200);
    assert(low == 999);
    assert(high == 998);
    return 0;
}
