#include "cios.h"

int paper_kraken_walkforward(const double *closes, size_t n, double *equity) {
    if (!closes || n < 20 || !equity) return -1;
    double pos = 0.0, entry = 0.0;
    for (size_t i = 20; i < n; ++i) {
        double hi = closes[i-20], lo = closes[i-20];
        for (size_t j = i-19; j < i; ++j) { if (closes[j] > hi) hi = closes[j]; if (closes[j] < lo) lo = closes[j]; }
        if (pos == 0.0 && closes[i] > hi) { pos = 1.0; entry = closes[i]; }
        else if (pos == 1.0 && closes[i] < lo) { *equity += (closes[i] - entry); pos = 0.0; }
    }
    if (pos == 1.0) *equity += (closes[n-1] - entry);
    return 0;
}
