#include <stddef.h>

double cvar_sim(const double *hist_returns, size_t n, double alpha) {
    if (!hist_returns || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    size_t tail = (size_t)(n * alpha);
    if (tail == 0) tail = 1;
    double sum = 0.0;
    for (size_t i = 0; i < tail && i < n; ++i) {
        sum += hist_returns[i];
    }
    return sum / (double)tail;
}
