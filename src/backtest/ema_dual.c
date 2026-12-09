#include <stdint.h>
int32_t walkforward_ema_align(const int32_t *p, int n, int f1, int f2) {
  if (n < f2) return 0;
  int32_t e1 = p[n-1], e2 = p[n-1];
  for (int i = n-f2; i < n; ++i) { e1 = (e1* (f1-1) + p[i])/f1; e2 = (e2*(f2-1) + p[i])/f2; }
  return (e1 > e2) ? 1 : -1;
}
