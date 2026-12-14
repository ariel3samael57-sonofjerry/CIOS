#include "cios_test.h"

static int test_position_sizing_low_vol(void) {
    double vol = 0.01;
    double size = position_size(10000.0, vol, 0.02);
    return size > 0.0 && size <= 5000.0;
}

static int test_position_sizing_high_vol(void) {
    double vol = 0.10;
    double size = position_size(10000.0, vol, 0.02);
    return size > 0.0 && size < 2000.0;
}

int run_position_sizing_tests(void) {
    return test_position_sizing_low_vol() &&
           test_position_sizing_high_vol();
}
