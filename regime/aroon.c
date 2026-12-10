#include "regime.h"

double aroon_filter(const double *high, const double *low, int len, int period) {
    if (len < period) return 0.0;
    int up = 0, dn = 0;
    double hh = high[len-1], ll = low[len-1];
    for (int i = 1; i <= period && i <= len; ++i) {
        if (high[len-i] > hh) { hh = high[len-i]; up = i; }
        if (low[len-i] < ll) { ll = low[len-i]; dn = i; }
    }
    double a_up = 100.0 * (period - up) / period;
    double a_dn = 100.0 * (period - dn) / period;
    return (a_up - a_dn) / 100.0; /* [-1,1] for regime */
}
