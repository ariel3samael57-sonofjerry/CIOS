#include <stdbool.h>

static bool adx_above_threshold(int adx, int thresh) {
    return adx >= thresh;
}

bool test_adx_gating(void) {
    return adx_above_threshold(25, 20) && !adx_above_threshold(15, 20);
}
