#include <stdbool.h>

bool numerics_rigour_test(void) {
    volatile double a = 1.0;
    volatile double b = 2.0;
    return (a + b) == 3.0;
}
