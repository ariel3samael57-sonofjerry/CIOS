#include <stdbool.h>

bool test_fp_add(void) {
    float a = 1.5f;
    float b = 2.5f;
    return (a + b) == 4.0f;
}

bool test_fp_mul(void) {
    double x = 3.0;
    double y = 4.0;
    return (x * y) == 12.0;
}
