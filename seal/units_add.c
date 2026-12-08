#include <stdint.h>
double seal_units_add(double a, double b, uint32_t ua, uint32_t ub) {
    if (ua != ub) return 0.0;
    return a + b;
}
