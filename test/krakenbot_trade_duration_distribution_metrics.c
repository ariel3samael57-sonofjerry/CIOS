#include "test.h"

static void test_trade_duration_distribution(void) {
    /* paper krakenbot metrics */
    assert(krakenbot_duration_mean() >= 0);
    assert(krakenbot_duration_stddev() >= 0);
}

int main(void) {
    test_trade_duration_distribution();
    return 0;
}
