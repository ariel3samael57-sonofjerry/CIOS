#include <stdint.h>
static int32_t sma_cross(double *p, int32_t n, int32_t *per) {
  if (n < 4) return 0;
  int32_t a = *per, b = a * 2;
  if (b > n / 2) b = n / 2;
  double s1 = 0, s2 = 0;
  for (int32_t i = n - a; i < n; i++) s1 += p[i];
  for (int32_t i = n - b; i < n; i++) s2 += p[i];
  s1 /= a; s2 /= b;
  *per = (s1 > s2) ? a + 1 : a - 1;
  if (*per < 2) *per = 2;
  return (s1 > s2 && p[n-2] <= p[n-3]) ? 1 : 0;
}
