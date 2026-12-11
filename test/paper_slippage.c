#include <assert.h>

static int slip(int price, int qty, int depth) {
    return price + (qty > depth ? (qty - depth) : 0);
}

int main(void) {
    assert(slip(100, 5, 10) == 100);
    assert(slip(100, 15, 10) == 105);
    return 0;
}
#include <assert.h>
#include "slippage.h"

static void test_varying_liquidity(void) {
    double liq[] = {100.0, 1000.0, 10000.0};
    for (int i = 0; i < 3; i++) {
        double slip = paper_slippage(500.0, liq[i]);
        assert(slip >= 0.0 && slip < 0.05);
    }
}

int main(void) {
    test_varying_liquidity();
    return 0;
}
