#include <stdint.h>
double kraken_fitness(const double *w, int regime, uint32_t n) {
  double s = 0.0;
  double r = (regime == 0) ? 0.6 : (regime == 1) ? 0.3 : 0.1;
  for (uint32_t i = 0; i < n; i++) s += w[i] * r;
  return s;
}
    base -= turnover * 0.02;  /* turnover penalty */
