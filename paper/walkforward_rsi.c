#include <stdint.h>

static int32_t rsi_div_backtest(const double *closes, size_t n, double threshold) {
    if (n < 14) return 0;
    int32_t paper_pnl = 0;
    for (size_t i = 14; i < n; ++i) {
        double avg_gain = 0, avg_loss = 0;
        for (size_t j = i-14; j < i; ++j) {
            double d = closes[j+1] - closes[j];
            if (d > 0) avg_gain += d; else avg_loss -= d;
        }
        double rsi = 100.0 - (100.0 / (1.0 + (avg_gain/14.0) / (avg_loss/14.0)));
        if (rsi < threshold) paper_pnl += 1;
    }
    return paper_pnl;
}
