#include <stdbool.h>
#include <stdint.h>

static int32_t cci_filter(int32_t tp, int32_t sma, int32_t mad) {
    if (mad == 0) return 0;
    return ((tp - sma) * 100) / (6 * mad);
}

bool test_cci_filter_basic(void) {
    return cci_filter(110, 100, 2) == 833;
}

bool test_cci_filter_zero_mad(void) {
    return cci_filter(110, 100, 0) == 0;
}

int main(void) {
    return test_cci_filter_basic() && test_cci_filter_zero_mad() ? 0 : 1;
}
