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
