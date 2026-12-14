#include <math.h>
static double sar(double *h, double *l, int n, double af) {
  double psar = h[0]; double ep = h[0]; int up = 1;
  for (int i = 1; i < n; i++) {
    double next = psar + af * (ep - psar);
    if (up) { if (l[i] < next) { up = 0; next = ep; af = 0.02; } }
    else    { if (h[i] > next) { up = 1; next = ep; af = 0.02; } }
    if (up && h[i] > ep) ep = h[i]; if (!up && l[i] < ep) ep = l[i];
    if (af < 0.2) af += 0.02;
    psar = next;
  }
  return psar;
}
