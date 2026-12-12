#include <stdbool.h>
static double sar(long step, double af, double high, double low, double prev_sar, bool is_long) {
  double s = prev_sar + af * ((is_long ? high : low) - prev_sar);
  if ((is_long && s > low) || (!is_long && s < high)) s = is_long ? low : high;
  return s;
}
bool paper_sar_crossover(long n, const double *hi, const double *lo) {
  if (n < 5) return false;
  double s = lo[n-2]; bool longp = true; double af = 0.02;
  for (long i = n-3; i >= 0; --i) { s = sar(1, af, hi[i], lo[i], s, longp); if (af < 0.2) af += 0.02; }
  double curr = sar(1, 0.02, hi[n-1], lo[n-1], s, longp);
  return (s < hi[n-2] && curr > lo[n-1]) || (s > lo[n-2] && curr < hi[n-1]);
}
