static int elder_impulse(struct indicator *ind, double *out, size_t n) {
    if (!ind || !out || n < 3) return -1;
    double ema = ind->close[0];
    double macd_hist = ind->close[0] - ind->close[1];
    for (size_t i = 1; i < n; i++) {
        ema = 0.2 * ind->close[i] + 0.8 * ema;
        double prev_hist = macd_hist;
        macd_hist = ind->close[i] - ema;
        out[i] = (ema > ind->close[i-1] && macd_hist > prev_hist) ? 1.0 :
                 (ema < ind->close[i-1] && macd_hist < prev_hist) ? -1.0 : 0.0;
    }
    return 0;
}

struct indicator_ops elder_ops = { .compute = elder_impulse };
#include <stdint.h>

int32_t elder_impulse(int ema_rising, int macd_rising) {
    if (ema_rising && macd_rising) return 1;
    if (!ema_rising && !macd_rising) return -1;
    return 0;
}
