#include <stddef.h>

double cios_calmar_custom(double const* ret, size_t n, size_t win) {
    if (!ret || n == 0 || win == 0 || win > n) return 0.0;
    double peak = 0.0, dd = 0.0, maxdd = 0.0, sum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum += ret[i];
        if (sum > peak) peak = sum;
        dd = peak - sum;
        if (dd > maxdd) maxdd = dd;
        if (i >= win) {
            sum -= ret[i - win];
        }
    }
    if (maxdd == 0.0) return 0.0;
    return sum / maxdd;
}
/* paper-only backtest metric */
static double calmar_ratio(double cagr, double max_dd) {
    if (max_dd == 0.0) return 0.0;
    return cagr / (max_dd < 0.0 ? -max_dd : max_dd);
}
