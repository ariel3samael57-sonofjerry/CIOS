#include <stdint.h>

int obv_divergence(const double *price, const double *vol, int len) {
    if (len < 2) return 0;
    double obv = 0.0;
    for (int i = 1; i < len; i++) {
        if (price[i] > price[i-1]) obv += vol[i];
        else if (price[i] < price[i-1]) obv -= vol[i];
    }
    double slope_p = price[len-1] - price[len-2];
    double slope_o = obv; /* simplified last delta */
    if ((slope_p > 0.0 && slope_o < 0.0) || (slope_p < 0.0 && slope_o > 0.0)) return 1;
    return 0;
}
