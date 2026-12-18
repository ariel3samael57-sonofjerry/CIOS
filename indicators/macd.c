#include <stdint.h>

void macd_compute(const double *prices, size_t n, double *hist, double *sig, size_t fast, size_t slow, size_t signal) {
    if (!prices || !hist || !sig || n < slow) return;
    double ema_fast = prices[0], ema_slow = prices[0], ema_sig = 0.0;
    const double af = 2.0 / (fast + 1), as = 2.0 / (slow + 1), asig = 2.0 / (signal + 1);
    for (size_t i = 1; i < n; ++i) {
        ema_fast = (prices[i] - ema_fast) * af + ema_fast;
        ema_slow = (prices[i] - ema_slow) * as + ema_slow;
        double macd_line = ema_fast - ema_slow;
        ema_sig = (macd_line - ema_sig) * asig + ema_sig;
        hist[i] = macd_line - ema_sig;
        sig[i] = ema_sig;
    }
}

static inline double ema(double prev, double price, int period) {
    double k = 2.0 / (period + 1);
    return price * k + prev * (1 - k);
}

void macd_compute(const double *prices, int n, double *macd, double *signal, double *hist) {
    if (n < 26) return;
    double ema12 = prices[0];
    double ema26 = prices[0];
    double ema9 = 0.0;
    for (int i = 1; i < n; ++i) {
        ema12 = ema(ema12, prices[i], 12);
        ema26 = ema(ema26, prices[i], 26);
        double m = ema12 - ema26;
        if (i == 26) ema9 = m;
        if (i >= 26) {
            ema9 = ema(ema9, m, 9);
            macd[i] = m;
            signal[i] = ema9;
            hist[i] = m - ema9;
        }
    }
}
