#include <stdint.h>
static double equity_smoothness(const double *curve, uint32_t n) {
    if (n < 2) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    for (uint32_t i = 1; i < n; i++) {
        double d = curve[i] - curve[i-1];
        sum += d; sum2 += d*d;
    }
    double var = (sum2 / (n-1)) - (sum*sum / ((n-1)*(n-1)));
    return var < 0.0 ? 0.0 : var;
}
