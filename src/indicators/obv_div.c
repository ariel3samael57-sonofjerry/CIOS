#include <stdbool.h>
#include <stddef.h>

bool obv_divergence(const double *price, const double *vol, size_t n) {
    if (n < 2) return false;
    double obv = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (price[i] > price[i-1]) obv += vol[i];
        else if (price[i] < price[i-1]) obv -= vol[i];
        if ((price[i] > price[i-1] && obv < 0.0) ||
            (price[i] < price[i-1] && obv > 0.0))
            return true;
    }
    return false;
}
