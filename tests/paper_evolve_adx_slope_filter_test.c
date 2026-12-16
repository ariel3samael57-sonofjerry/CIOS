#include "test.h"

static int adx_slope_filter_refine(int slope) {
    return (slope > 0 && slope < 25) ? 1 : 0;
}

int main(void) {
    TEST_ASSERT(adx_slope_filter_refine(10) == 1);
    TEST_ASSERT(adx_slope_filter_refine(30) == 0);
    TEST_ASSERT(adx_slope_filter_refine(-5) == 0);
    return 0;
}
