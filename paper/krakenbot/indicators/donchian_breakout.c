#include <stdint.h>
int donchian_breakout(const double *hi, const double *lo, double close, int n) {
    double upper = hi[0], lower = lo[0];
    for (int i = 1; i < n; i++) {
        if (hi[i] > upper) upper = hi[i];
        if (lo[i] < lower) lower = lo[i];
    }
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
