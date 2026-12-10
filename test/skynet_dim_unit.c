#include <stdbool.h>

bool test_dim_conversion(void) {
    double m = 1.0;
    double mm = m * 1000.0;
    return mm == 1000.0;
}
