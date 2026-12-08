#include <math.h>

static int test_add_stability(void) {
    double a = 0.1 + 0.2;
    double b = 0.3;
    return fabs(a - b) < 1e-9;
}

static int test_mul_stability(void) {
    double x = 1.0 / 3.0;
    double y = x * 3.0;
    return fabs(y - 1.0) < 1e-9;
}

int main(void) {
    if (!test_add_stability()) return 1;
    if (!test_mul_stability()) return 1;
    return 0;
}
