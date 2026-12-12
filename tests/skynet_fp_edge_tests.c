#include <stdint.h>
static int fp_edge_nan_inf(void) {
    volatile double z = 0.0, n = 0.0 / z, i = 1.0 / z;
    if (!(n != n) || !(i > 1e308)) return 0;
    return 1;
}
int main(void) { return fp_edge_nan_inf() ? 0 : 1; }
