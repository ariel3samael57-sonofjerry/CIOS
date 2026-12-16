#include "cios.h"

int walkforward_funding_study(double *rates, size_t n, double *pnl) {
    if (!rates || !pnl || n < 4) return -1;
    double paper_pnl = 0.0;
    for (size_t w = 0; w < n - 3; w += 2) {
        double f = rates[w] + rates[w+1];
        paper_pnl += f * 0.001; /* paper only */
    }
    *pnl = paper_pnl;
    return 0;
}
