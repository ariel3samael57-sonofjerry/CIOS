#include <stdio.h>
#include <math.h>
#include <assert.h>

/*
 * Skynet floating-point rigor test harness.
 * Validates deterministic behavior of floating-point operations
 * in the Skynet kernel.
 */

static int test_floating_point_rigor(void) {
    // Test 1: Basic addition
    double a = 0.1;
    double b = 0.2;
    double sum = a + b;
    
    // Verify that 0.1 + 0.2 is not exactly 0.3 due to IEEE 754
    if (sum == 0.3) {
        fprintf(stderr, "FAIL: 0.1 + 0.2 should not equal 0.3 exactly\n");
        return 1;
    }
    
    // Test 2: Verify within epsilon
    double expected = 0.3;
    double epsilon = 1e-9;
    if (fabs(sum - expected) > epsilon) {
        fprintf(stderr, "FAIL: 0.1 + 0.2 = %f, expected ~%f\n", sum, expected);
        return 1;
    }
    
    // Test 3: Multiplication
    double c = 1.5;
    double d = 2.0;
    double product = c * d;
    if (product != 3.0) {
        fprintf(stderr, "FAIL: 1.5 * 2.0 = %f, expected 3.0\n", product);
        return 1;
    }
    
    printf("PASS: Skynet floating-point rigor tests\n");
    return 0;
}

int main(void) {
    return test_floating_point_rigor();
}
