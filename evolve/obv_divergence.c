#include <stdint.h>
int obv_divergence(const int32_t *price, const int32_t *vol, int n) {
    if (n < 2) return 0;
    int obv = 0, prev = 0, div = 0;
    for (int i = 1; i < n; ++i) {
        if (price[i] > price[i-1]) obv += vol[i];
        else if (price[i] < price[i-1]) obv -= vol[i];
        if ((price[i] > price[i-1]) != (obv > prev)) ++div;
        prev = obv;
    }
    return div;
}
