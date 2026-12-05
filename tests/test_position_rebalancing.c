#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "position_rebalancing.h"

void test_rebalance() {
    // Test data
    double current_positions[] = {100.0, 200.0, 300.0};
    double target_weights[] = {0.33, 0.33, 0.34};
    double rebalanced_positions[3];

    // Call the rebalancing function
    rebalance_positions(current_positions, target_weights, rebalanced_positions, 3);

    // Check the results
    if (fabs(rebalanced_positions[0] - 33.33) < 0.01 &&
        fabs(rebalanced_positions[1] - 66.67) < 0.01 &&
        fabs(rebalanced_positions[2] - 99.99) < 0.01) {
        printf("Test passed.\n");
    } else {
        printf("Test failed.\n");
    }
}

int main() {
    test_rebalance();
    return 0;
}
