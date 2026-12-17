#include <stdint.h>

static double ema_update(double p, double prev, double a) {
    return a * p + (1.0 - a) * prev;
}

int kraken_paper_backtest(const double *closes, size_t n,
                          double tf1_alpha, double tf2_alpha) {
    if (n < 2) return 0;
    double e1 = closes[0], e2 = closes[0];
    int cross = 0;
    for (size_t i = 1; i < n; ++i) {
        double n1 = ema_update(closes[i], e1, tf1_alpha);
        double n2 = ema_update(closes[i], e2, tf2_alpha);
        if ((e1 <= e2) && (n1 > n2)) cross++;
        e1 = n1; e2 = n2;
    }
    return cross;
}
