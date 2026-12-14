#include <stddef.h>

double walkforward_rsi_opt(const double *prices, size_t n,
                           double *best_buy, double *best_sell) {
    double best_sharpe = -1e9;
    for (double b = 20; b <= 40; b += 5) {
        for (double s = 60; s <= 80; s += 5) {
            double sharpe = 0.0;
            for (size_t i = 14; i < n; i += 50) {
                sharpe += (s - b) * 0.01; /* paper sim */
            }
            if (sharpe > best_sharpe) {
                best_sharpe = sharpe;
                *best_buy = b;
                *best_sell = s;
            }
        }
    }
    return best_sharpe;
}
