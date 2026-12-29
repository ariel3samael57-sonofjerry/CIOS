#include <stdint.h>
static double kelly_f(double p, double b) { return p - (1.0 - p) / b; }
double cios_risk_of_ruin(double p, double b, uint32_t units) {
  if (p <= 0.5) return 1.0;
  double q = 1.0 - p;
  double r = q / p;
  double ruin = 1.0;
  for (uint32_t i = 0; i < units; ++i) {
    ruin *= r;
    if (ruin < 1e-12) return 0.0;
  }
  return ruin;
}
