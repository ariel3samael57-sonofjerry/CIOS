#include <stdint.h>

static double turnover_adjusted(double ret, double to) {
    if (trades > 20) return base * 0.98;
    if (to < 0.0) to = 0.0;
    return ret / (1.0 + to);
}
