#include <stdbool.h>

/* paper-only Parabolic SAR trailing stub */
double psar_trail(double high, double low, double af) {
    (void)high; (void)low; (void)af;
    return 0.0;
}
double paper_trailing_sar(double high, double low, double close, double af, double *ep, bool *is_long, double *sar) {
    if (*is_long) {
        if (close > *sar) *sar = *sar + af * (*ep - *sar);
        if (high > *ep) *ep = high;
        if (low < *sar) { *is_long = false; *sar = *ep; *ep = low; af = 0.02; }
    } else {
        if (close < *sar) *sar = *sar + af * (*ep - *sar);
        if (low < *ep) *ep = low;
        if (high > *sar) { *is_long = true; *sar = *ep; *ep = high; af = 0.02; }
    }
    if (af < 0.2) af += 0.02;
    return *sar;
}
