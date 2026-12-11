#include <stdint.h>

static double psar_trail(double high, double low, double close, double af, double *ep, int *dir) {
    double sar = *ep;
    if (*dir > 0) {
        if (low < sar) { *dir = -1; sar = *ep; *ep = high; af = 0.02; }
        else if (high > *ep) { *ep = high; if (af < 0.2) af += 0.02; }
    } else {
        if (high > sar) { *dir = 1; sar = *ep; *ep = low; af = 0.02; }
        else if (low < *ep) { *ep = low; if (af < 0.2) af += 0.02; }
    }
    return sar;
}
