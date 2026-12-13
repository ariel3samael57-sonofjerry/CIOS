#include <stdbool.h>
#include <math.h>

bool skynet_test_fp_intrinsics(void) {
    volatile double x = 1.5;
    volatile double y = 2.5;
    double sum = x + y;
    double prod = x * y;
    return (sum == 4.0) && (prod == 3.75);
}
