#include "cios.h"

int walkforward_pivot_breakout(const double *closes, size_t n, double *equity) {
    if (!closes || n < 5 || !equity) return -1;
    double pos = 0.0, eq = 10000.0;
    for (size_t i = 4; i < n; ++i) {
        double pivot = (closes[i-4] + closes[i-3] + closes[i-2] + closes[i-1]) / 4.0;
        if (pos == 0.0 && closes[i] > pivot) { pos = eq / closes[i]; }
        else if (pos > 0.0 && closes[i] < pivot) { eq = pos * closes[i]; pos = 0.0; }
        equity[i] = eq;
    }
    if (pos > 0.0) equity[n-1] = pos * closes[n-1];
    return 0;
}
