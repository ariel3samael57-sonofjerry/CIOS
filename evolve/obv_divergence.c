#include <stddef.h>

int obv_divergence(const int *price, const long *vol, size_t n) {
    if (n < 2) return 0;
    long obv = 0;
    int div = 0;
    for (size_t i = 1; i < n; ++i) {
        if (price[i] > price[i-1]) obv += vol[i];
        else if (price[i] < price[i-1]) obv -= vol[i];
        if ((price[i] > price[i-1] && obv < 0) ||
            (price[i] < price[i-1] && obv > 0)) div = 1;
    }
    return div;
}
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
