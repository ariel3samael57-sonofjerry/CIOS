#include <stdio.h>
#include <math.h>

static int test_double_precision(void) {
    double a = 0.1;
    double b = 0.2;
    double c = a + b;
    double expected = 0.3;
    if (fabs(c - expected) > 1e-15) {
        return 1;
    }
    return 0;
}

static int test_nan_propagation(void) {
    double nan_val = NAN;
    double result = nan_val + 1.0;
    if (!isnan(result)) {
        return 1;
    }
    return 0;
}

static int test_infinity_arithmetic(void) {
    double inf = INFINITY;
    double result = inf - inf;
    if (!isnan(result)) {
        return 1;
    }
    return 0;
}

int main(void) {
    int failures = 0;
    if (test_double_precision()) failures++;
    if (test_nan_propagation()) failures++;
    if (test_infinity_arithmetic()) failures++;
    
    if (failures > 0) {
        printf("FAILED: %d tests\n", failures);
        return 1;
    }
    
    printf("PASSED: all floating point rigor tests\n");
    return 0;
}
