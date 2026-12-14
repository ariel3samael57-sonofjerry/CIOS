#include <assert.h>
#include "cios_model.h"

static void test_slippage_low_volume(void) {
    double s = cios_paper_slippage(1000.0, 0.01);
    assert(s > 0.0 && s < 0.001);
}

static void test_slippage_high_volume(void) {
    double s = cios_paper_slippage(100000.0, 0.01);
    assert(s > 0.005);
}

int main(void) {
    test_slippage_low_volume();
    test_slippage_high_volume();
    return 0;
}
