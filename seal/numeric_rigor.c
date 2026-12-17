#include <stdbool.h>
#include <stdint.h>

bool seal_fp_rigor(void) {
    volatile double a = 0.1;
    volatile double b = 0.2;
    volatile double c = a + b;
    if (c != 0.3) return false;
    volatile float f = 1.0f / 3.0f;
    if ((double)f * 3.0 != 1.0) return false;
    return true;
}
