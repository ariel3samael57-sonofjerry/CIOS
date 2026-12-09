#include <stdint.h>
void pareto_front(uint32_t *fit, uint32_t n) {
  for (uint32_t i=0; i<n; i++) {
    uint32_t dom=0;
    for (uint32_t j=0; j<n; j++) if (fit[j]<fit[i]) dom++;
    if (!dom) fit[i]|=0x80000000;
  }
}
#include <stdint.h>

/* Paper Kraken: bootstrap CI for backtest metric (freestanding C11) */
double kraken_bootstrap_ci(const double *rets, uint32_t n, uint32_t B, double alpha) {
    if (!rets || n < 2 || B < 1) return 0.0;
    double sum = 0.0;
    for (uint32_t b = 0; b < B; b++) {
        double bs = 0.0;
        for (uint32_t i = 0; i < n; i++) {
            uint32_t j = (uint32_t)((b * 6364136223846793005ULL + i) % n);
            bs += rets[j];
        }
        sum += bs / n;
    }
    return sum / B; /* placeholder mean; extend for quantiles */
}
