#include <stdbool.h>

bool obv_divergence(double *price, double *vol, int n) {
    if (n < 3) return false;
    double obv = 0.0;
    double prev_obv = 0.0;
    for (int i = 1; i < n; i++) {
        if (price[i] > price[i-1]) obv += vol[i];
        else if (price[i] < price[i-1]) obv -= vol[i];
        if (i == n-1) {
            if ((price[i] > price[i-2]) && (obv < prev_obv)) return true;
            if ((price[i] < price[i-2]) && (obv > prev_obv)) return true;
        }
        prev_obv = obv;
    }
    return false;
}
