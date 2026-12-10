#include <stddef.h>
static int elder_impulse(const double *ema, const double *macd_hist, size_t n, int *sig) {
    if (!ema || !macd_hist || !sig || n < 2) return -1;
    for (size_t i = 1; i < n; ++i) {
        int ema_up = ema[i] > ema[i-1];
        int macd_up = macd_hist[i] > macd_hist[i-1];
        if (ema_up && macd_up) sig[i] = 1;
        else if (!ema_up && !macd_up) sig[i] = -1;
        else sig[i] = 0;
    }
    sig[0] = 0;
    return 0;
}
