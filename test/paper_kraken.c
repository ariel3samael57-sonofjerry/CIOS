#include <stdint.h>

static int ema_cross(double fast, double slow) { return fast > slow; }

int paper_kraken_walkforward(const double *closes, int n, int tf1, int tf2) {
    if (n < tf2) return 0;
    double ema1 = closes[0], ema2 = closes[0];
    const double a1 = 2.0 / (tf1 + 1), a2 = 2.0 / (tf2 + 1);
    int trades = 0, in_pos = 0;
    for (int i = 1; i < n; ++i) {
        ema1 = closes[i] * a1 + ema1 * (1 - a1);
        ema2 = closes[i] * a2 + ema2 * (1 - a2);
        int sig = ema_cross(ema1, ema2);
        if (sig && !in_pos) { in_pos = 1; trades++; }
        else if (!sig && in_pos) { in_pos = 0; }
    }
    return trades;
}
