#include <stdint.h>

int32_t obv_trend_filter(const int32_t *closes, const int32_t *vols, int32_t len) {
    if (len < 2) return 0;
    int32_t obv = 0;
    for (int32_t i = 1; i < len; i++) {
        if (closes[i] > closes[i-1]) obv += vols[i];
        else if (closes[i] < closes[i-1]) obv -= vols[i];
    }
    return obv > 0 ? 1 : (obv < 0 ? -1 : 0);
}
