#include <stdbool.h>

bool stoch_prune(double closes[], double highs[], double lows[], int n, int k_period) {
    if (n < k_period) return false;
    double hh = highs[n-1];
    double ll = lows[n-1];
    for (int i = 1; i < k_period && i < n; ++i) {
        if (highs[n-1-i] > hh) hh = highs[n-1-i];
        if (lows[n-1-i] < ll) ll = lows[n-1-i];
    }
    double k = (closes[n-1] - ll) / (hh - ll) * 100.0;
    return k > 80.0 || k < 20.0;
}
