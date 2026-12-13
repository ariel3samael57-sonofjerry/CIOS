#include <stdint.h>

static double vw_rsi_backtest(const double *closes, const double *volumes, size_t n, double period) {
    if (n < 2 || period < 1.0) return 0.0;
    double gain = 0.0, loss = 0.0, wsum = 0.0;
    for (size_t i = 1; i < n && i <= (size_t)period; ++i) {
        double ch = closes[i] - closes[i-1];
        double w = volumes[i];
        if (ch > 0) gain += ch * w; else loss -= ch * w;
        wsum += w;
    }
    if (wsum == 0.0) return 50.0;
    double rs = (loss == 0.0) ? 100.0 : (gain / loss);
    return 100.0 - (100.0 / (1.0 + rs));
}
