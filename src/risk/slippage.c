#include "risk.h"

double simulate_slippage(double size, double vol) {
    if (size <= 0 || vol <= 0) return size;
    double impact = vol * 0.001 * size;
    return size - impact;
}

int mc_position_outcomes(double* sizes, int n, double vol) {
    for (int i = 0; i < n; i++) sizes[i] = simulate_slippage(sizes[i], vol);
    return n;
}
