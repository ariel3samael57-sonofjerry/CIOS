#include <stdint.h>

static inline double adx_dm(double curr_high, double prev_high, double curr_low, double prev_low) {
    double up = curr_high - prev_high;
    double down = prev_low - curr_low;
    if (up > down && up > 0) return up;
    if (down > up && down > 0) return down;
    return 0.0;
}

double adx_calc(const double *high, const double *low, int len, int period) {
    if (len < period + 1) return 0.0;
    double sum = 0.0;
    for (int i = 1; i <= period; i++) sum += adx_dm(high[i], high[i-1], low[i], low[i-1]);
    return sum / period;
}
