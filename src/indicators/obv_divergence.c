#include <stddef.h>

int obv_divergence_signal(const double *close, const double *volume, size_t n) {
    if (n < 3) return 0;
    double obv = 0.0, prev_obv = 0.0;
    int price_hh = 0, obv_lh = 0;
    for (size_t i = 1; i < n; ++i) {
        if (close[i] > close[i-1]) obv += volume[i];
        else if (close[i] < close[i-1]) obv -= volume[i];
        if (close[i] > close[i-2] && close[i-1] <= close[i-2]) price_hh = 1;
        if (obv > prev_obv && obv < obv - volume[i]) obv_lh = 1;
        prev_obv = obv;
    }
    return (price_hh && obv_lh) ? -1 : 0;
}
