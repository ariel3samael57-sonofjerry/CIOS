int regime_filter(double price, double prev_price) {
    if (prev_price == 0.0) return 0;
    double roc = (price - prev_price) / prev_price;
    if (roc > 0.05) return 1;
    if (roc < -0.05) return -1;
    return 0;
}
#include <stdint.h>

int kraken_monthly_regime_shift(const double *returns, int n) {
    if (n < 30) return 0;
    double mu1 = 0.0, mu2 = 0.0;
    int m = n / 2;
    for (int i = 0; i < m; i++) mu1 += returns[i];
    for (int i = m; i < n; i++) mu2 += returns[i];
    mu1 /= m; mu2 /= (n - m);
    double var = 0.0;
    for (int i = 0; i < n; i++) {
        double d = returns[i] - (i < m ? mu1 : mu2);
        var += d * d;
    }
    return (var / n > 0.01) ? 1 : 0;
}
#include <stdint.h>

static double hurst(double *x, int n) {
    if (n < 8) return 0.5;
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += x[i];
    mean /= n;
    double adj = 0.0, rs = 0.0, std = 0.0;
    for (int i = 0; i < n; i++) {
        adj += x[i] - mean;
        if (adj > rs) rs = adj;
        if (adj < -rs) rs = -adj;
        std += (x[i] - mean) * (x[i] - mean);
    }
    std = (std / n > 0) ? std / n : 1e-9;
    return rs / (n * std);
}

int regime_filter(double *win, int len) {
    double h = hurst(win, len);
    return (h > 0.5) ? 1 : 0;
}
