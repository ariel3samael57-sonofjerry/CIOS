#include <stdbool.h>

bool test_fp_intrinsics(void) {
    double a = 1.0;
    double b = 2.0;
    double c = a + b;
    double d = a * b;
    return (c == 3.0) && (d == 2.0);
}
