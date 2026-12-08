#include <stdint.h>

/* paper/testnet only; historical volume-based slippage */
double cios_slippage_impact(uint64_t vol, uint64_t liq) {
    if (liq == 0) return 0.0;
    double impact = (double)vol / (double)liq;
    return impact > 0.05 ? 0.05 : impact;
}
