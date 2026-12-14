#include <stdint.h>

int32_t obv_trend_filter(const int32_t *close, const uint32_t *vol, size_t n, int32_t *obv) {
    if (n < 2) return 0;
    obv[0] = 0;
    for (size_t i = 1; i < n; ++i) {
        if (close[i] > close[i-1]) obv[i] = obv[i-1] + (int32_t)vol[i];
        else if (close[i] < close[i-1]) obv[i] = obv[i-1] - (int32_t)vol[i];
        else obv[i] = obv[i-1];
    }
    return (obv[n-1] > obv[n-2]) ? 1 : (obv[n-1] < obv[n-2]) ? -1 : 0;
}
