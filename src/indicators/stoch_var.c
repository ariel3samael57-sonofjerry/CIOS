#include <stdint.h>

double stoch_var(double closes[], double highs[], double lows[], size_t len, size_t period) {
    if (len < period) return 0.0;
    double hh = highs[len-1], ll = lows[len-1];
    for (size_t i = len-period; i < len; i++) {
        if (highs[i] > hh) hh = highs[i];
        if (lows[i] < ll) ll = lows[i];
    }
    double k = (closes[len-1] - ll) / (hh - ll) * 100.0;
    return k > 80.0 ? k * 0.9 : k;
}
