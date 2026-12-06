#include <stdio.h>
#include <stdlib.h>
#include "circuit_breaker.h"

void test_drawdown_circuit_breaker() {
    // Initialize mock data
    CircuitBreaker cb;
    cb.drawdown_limit = 1000;
    cb.current_value = 950;

    // Call the function to test
    bool should_stop = check_drawdown(&cb);

    // Check if the function behaves as expected
    if (!should_stop) {
        printf("Test failed: Expected to stop trading but did not.\n");
        exit(1);
    }

    // Reset values
    cb.current_value = 1100;

    // Call the function again
    should_stop = check_drawdown(&cb);

    // Check if the function behaves as expected
    if (should_stop) {
        printf("Test failed: Expected to continue trading but stopped.\n");
        exit(1);
    }

    printf("All tests passed!\n");
}

int main() {
    test_drawdown_circuit_breaker();
    return 0;
}
