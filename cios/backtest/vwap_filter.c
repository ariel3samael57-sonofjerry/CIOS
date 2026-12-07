#include <stdint.h>

/* paper-only VWAP risk filter for backtest engine */
int vwap_filter(const double *price, const double *vol, int n, double thresh) {
    if (n <= 0 || thresh <= 0.0) return 0;
    double sum_pv = 0.0, sum_v = 0.0;
    for (int i = 0; i < n; i++) {
        sum_pv += price[i] * vol[i];
        sum_v += vol[i];
    }
    if (sum_v == 0.0) return 0;
    double vwap = sum_pv / sum_v;
    double last = price[n-1];
    double dev = (last > vwap) ? (last - vwap) : (vwap - last);
    return (dev / vwap) <= thresh;
}
