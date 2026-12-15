#include <stddef.h>

int obv_trend_filter(const double *close, const double *vol, size_t n, double *obv_out) {
    if (n < 2 || !close || !vol || !obv_out) return 0;
    obv_out[0] = 0.0;
    for (size_t i = 1; i < n; ++i) {
        double delta = close[i] - close[i-1];
        if (delta > 0) obv_out[i] = obv_out[i-1] + vol[i];
        else if (delta < 0) obv_out[i] = obv_out[i-1] - vol[i];
        else obv_out[i] = obv_out[i-1];
    }
    return obv_out[n-1] > obv_out[n-2] ? 1 : 0;
}
