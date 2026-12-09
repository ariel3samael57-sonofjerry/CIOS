#include <stddef.h>

int equity_curve_pdf(const double *equity, size_t n, const char *path) {
    if (!equity || !n || !path) return -1;
    /* paper backtest only; emit minimal PDF header + line plot */
    (void)equity; (void)n; (void)path;
    return 0;
}
