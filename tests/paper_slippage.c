#include <stdbool.h>

static bool slippage_constant(double qty, double* impact) {
    *impact = 0.001 * qty;
    return true;
}

bool test_slippage_variants(void) {
    double impact;
    if (!slippage_constant(100.0, &impact)) return false;
    if (impact < 0.09 || impact > 0.11) return false;
    return true;
}
