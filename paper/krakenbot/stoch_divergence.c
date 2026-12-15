#include <stdbool.h>

static double stoch_k(double c, double l14, double h14) {
    if (h14 == l14) return 50.0;
    return 100.0 * (c - l14) / (h14 - l14);
}

bool detect_stoch_divergence(const double closes[], const double highs[], const double lows[], int n) {
    if (n < 14) return false;
    double k_prev = stoch_k(closes[n-2], lows[n-14], highs[n-14]);
    double k_curr = stoch_k(closes[n-1], lows[n-13], highs[n-13]);
    bool price_higher = closes[n-1] > closes[n-2];
    bool k_lower = k_curr < k_prev;
    return price_higher && k_lower;
}
