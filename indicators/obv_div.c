#include <stddef.h>

int obv_divergence(const double *price, const double *vol, size_t n) {
    if (n < 3) return 0;
    double obv = 0.0, prev_obv = 0.0;
    int bull = 0, bear = 0;
    for (size_t i = 1; i < n; ++i) {
        if (price[i] > price[i-1]) obv += vol[i];
        else if (price[i] < price[i-1]) obv -= vol[i];
        if (i > 1) {
            if (price[i] > price[i-1] && obv < prev_obv) bear = 1;
            if (price[i] < price[i-1] && obv > prev_obv) bull = 1;
        }
        prev_obv = obv;
    }
    return bull ? -1 : bear ? 1 : 0;
}
