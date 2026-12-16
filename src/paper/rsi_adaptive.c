#include <stdint.h>
double cios_paper_rsi_adaptive(const double *p, int n, int minp, int maxp) {
  if (n < 2 || minp < 2) return 50.0;
  int per = minp + (n % (maxp - minp + 1));
  double ch = 0.0, prev = p[0];
  for (int i = 1; i < n && i <= per; ++i) ch += p[i] - prev, prev = p[i];
  return (ch > 0.0) ? 100.0 * ch / (ch + 1.0) : 50.0;
}
