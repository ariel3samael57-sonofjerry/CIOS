#include <stddef.h>

int donchian_breakout(const double *hi, const double *lo, const double *cl, size_t n, size_t p) {
    if (n < p + 1 || !hi || !lo || !cl) return 0;
    double up = hi[n-p-1], dn = lo[n-p-1];
    for (size_t i = n-p; i < n-1; ++i) {
        if (hi[i] > up) up = hi[i];
        if (lo[i] < dn) dn = lo[i];
    }
    if (cl[n-1] > up) return 1;
    if (cl[n-1] < dn) return -1;
    return 0;
}
#include <stdint.h>

void donchian(double *hi, double *lo, int n, double *up, double *dn, int len) {
  for (int i = n-1; i < len; i++) {
    double h = hi[i], l = lo[i];
    for (int j = 1; j < n; j++) {
      if (hi[i-j] > h) h = hi[i-j];
      if (lo[i-j] < l) l = lo[i-j];
    }
    up[i] = h; dn[i] = l;
  }
}
