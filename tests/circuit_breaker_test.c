#include <stdio.h>
#include <stdlib.h>
#include "cios-model.h"

void test_drawdown_circuit_breaker() {
    // Initialize mock environment
    mock_environment_init();

    // Simulate a drawdown scenario
    simulate_drawdown(100);

    // Check if the circuit breaker triggers
    if (!is_circuit_breaker_triggered()) {
        printf("Test failed: Circuit breaker should have triggered.\n");
        exit(EXIT_FAILURE);
    }

    printf("Test passed: Circuit breaker triggered as expected.\n");
}

int main() {
    test_drawdown_circuit_breaker();
    return 0;
}
