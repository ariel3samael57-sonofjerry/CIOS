#include <stdint.h>

static double tenkan_sen(const double *h, const double *l, int p, int i) {
    double hh = h[i], ll = l[i];
    for (int k = 1; k < p && i - k >= 0; k++) {
        if (h[i - k] > hh) hh = h[i - k];
        if (l[i - k] < ll) ll = l[i - k];
    }
    return (hh + ll) / 2.0;
}

static double ichimoku(const double *h, const double *l, int i) {
    double t = tenkan_sen(h, l, 9, i);
    double k = tenkan_sen(h, l, 26, i);
    return (t + k) / 2.0;
}
