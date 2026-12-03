#include <stdint.h>

static double ema_update(double prev, double price, int period) {
    double k = 2.0 / (period + 1);
    return price * k + prev * (1.0 - k);
}

int backtest_ema_crossover(const double *csv_close, int n, int tf1, int tf2) {
    if (n < tf2) return 0;
    double e1 = csv_close[0];
    double e2 = csv_close[0];
    for (int i = 1; i < n; i++) {
        e1 = ema_update(e1, csv_close[i], tf1);
        e2 = ema_update(e2, csv_close[i], tf2);
    }
    return e1 > e2 ? 1 : -1;
}
