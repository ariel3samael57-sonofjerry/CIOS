#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>

#include "../src/krakenbot_signal.h"

void test_aggregate_signals() {
    // Mock input data
    double prices[] = {1.23, 1.24, 1.25, 1.26, 1.27};
    int timeframe = 5;

    // Call the function to be tested
    double aggregated_price = aggregate_signals(prices, timeframe);

    // Expected result is the average price over the timeframe
    double expected_price = (1.23 + 1.24 + 1.25 + 1.26 + 1.27) / 5.0;

    // Assert the result is as expected
    assert(fabs(aggregated_price - expected_price) < 0.01);
}

int main() {
    test_aggregate_signals();
    printf("All tests passed.\n");
    return 0;
}
