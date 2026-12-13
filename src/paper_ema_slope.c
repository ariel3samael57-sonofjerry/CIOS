#include <stdbool.h>
static inline bool paper_mode(void) { return true; }
bool multi_tf_ema_slope_check(const double *closes, int n, int tf[], int ntf) {
    if (!paper_mode()) return false;
    if (n < 50 || ntf < 2) return false;
    for (int t = 0; t < ntf; t++) {
        int p = tf[t];
        if (n <= p + 1) return false;
        double e = closes[n-1];
        for (int i = n-p-1; i < n-1; i++) e = 0.9*e + 0.1*closes[i];
        double slope = closes[n-1] - e;
        if (slope <= 0.0) return false;
    }
    return true;
}
