#include <assert.h>
#include "../risk/slippage.h"

static void test_volume_spike(void) {
    double base = 0.01;
    double vol = 100000.0;
    double slip = paper_slippage(base, vol);
    assert(slip >= base);
    assert(slip < 0.5);
}

int main(void) {
    test_volume_spike();
    return 0;
}
