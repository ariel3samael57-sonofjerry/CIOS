#include <stdint.h>
double tsmom_12_1(const double *r, int n) {
  if (n < 13) return 0.0;
  double mom = 0.0;
  for (int i = 1; i <= 12; ++i) mom += r[n-i];
  mom -= r[n-1];
  return mom;
}
