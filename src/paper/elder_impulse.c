#include "detector.h"
int elder_impulse_detect(const double *close, int len) {
    if (len < 26) return 0;
    double ema = close[len-1];
    double macd_hist = close[len-1] - close[len-2];
    return (ema > close[len-2] && macd_hist > 0) ? 1 : 0;
}
