#include <math.h>

double volume_weighted_rsi(const double *prices, const double *volumes, int len, int period) {
    if (len < period + 1) return 50.0;
    double gain = 0.0, loss = 0.0, vsum = 0.0;
    for (int i = 1; i <= period; i++) {
        double ch = prices[i] - prices[i-1];
        double vw = ch * volumes[i];
        if (vw > 0) gain += vw; else loss -= vw;
        vsum += volumes[i];
    }
    double rs = (loss == 0.0) ? 100.0 : gain / loss;
    return 100.0 - (100.0 / (1.0 + rs));
}
