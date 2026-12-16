#include <stdint.h>

double paper_obv_slope(const double *close, const double *vol, int n) {
    if (n < 2) return 0.0;
    double obv = 0.0;
    for (int i = 1; i < n; i++) {
        if (close[i] > close[i-1]) obv += vol[i];
        else if (close[i] < close[i-1]) obv -= vol[i];
    }
    return obv / (n - 1);
}
