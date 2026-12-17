#include <stdbool.h>

double cios_sar(const double *high, const double *low, int len,
               double af0, double af_max, double af_step) {
    if (len < 2) return 0.0;
    double sar = low[0];
    double ep = high[0];
    double af = af0;
    bool longp = true;
    for (int i = 1; i < len; i++) {
        double next = sar + af * (ep - sar);
        if (longp) {
            if (low[i] < next) { longp = false; sar = ep; ep = low[i]; af = af0; }
            else { if (high[i] > ep) { ep = high[i]; af = (af < af_max) ? af + af_step : af_max; } }
        } else {
            if (high[i] > next) { longp = true; sar = ep; ep = high[i]; af = af0; }
            else { if (low[i] < ep) { ep = low[i]; af = (af < af_max) ? af + af_step : af_max; } }
        }
        sar = next;
    }
    return sar;
}
