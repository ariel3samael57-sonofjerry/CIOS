#include <stdint.h>

int32_t obv_trend_filter(const int32_t *close, const int32_t *vol, int32_t len) {
    if (len < 2) return 0;
    int32_t obv = 0;
    for (int32_t i = 1; i < len; i++) {
        if (close[i] > close[i-1]) obv += vol[i];
        else if (close[i] < close[i-1]) obv -= vol[i];
    }
    int32_t mid = len / 2;
    int32_t obv_mid = 0;
    for (int32_t i = 1; i < mid; i++) {
        if (close[i] > close[i-1]) obv_mid += vol[i];
        else if (close[i] < close[i-1]) obv_mid -= vol[i];
    }
    return (obv > obv_mid) ? 1 : (obv < obv_mid) ? -1 : 0;
}
