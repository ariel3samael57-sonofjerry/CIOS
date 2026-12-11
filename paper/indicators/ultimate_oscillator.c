#include <stdint.h>

static inline double min_d(double a, double b) { return a < b ? a : b; }
static inline double max_d(double a, double b) { return a > b ? a : b; }

double ultimate_oscillator(const double *high, const double *low, const double *close, int len) {
    if (len < 28) return 0.0;
    double bp7 = 0, tr7 = 0, bp14 = 0, tr14 = 0, bp28 = 0, tr28 = 0;
    for (int i = 1; i < len; ++i) {
        double bp = close[i] - min_d(low[i], close[i-1]);
        double tr = max_d(high[i], close[i-1]) - min_d(low[i], close[i-1]);
        if (i <= 7) { bp7 += bp; tr7 += tr; }
        if (i <= 14) { bp14 += bp; tr14 += tr; }
        bp28 += bp; tr28 += tr;
    }
    double denom = 4*tr7 + 2*tr14 + tr28;
    if (denom == 0) return 50.0;
    return 100.0 * (4*bp7 + 2*bp14 + bp28) / denom;
}
