#include <stddef.h>

double calmar_ratio_rolling(const double *pnl, size_t n, size_t w) {
    if (!pnl || n < w || w < 2) return 0.0;
    double peak = pnl[0], dd = 0.0, maxdd = 0.0, sum = 0.0;
    for (size_t i = 0; i < w; ++i) {
        sum += pnl[i];
        if (pnl[i] > peak) peak = pnl[i];
        dd = peak - pnl[i];
        if (dd > maxdd) maxdd = dd;
    }
    return maxdd > 0.0 ? (sum / w) / maxdd : 0.0;
}
