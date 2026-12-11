#include <stdint.h>
static int walk_forward_cv(const double *btc, int n, int folds) {
  if (n < 5 || folds != 5) return 0;
  int fold = n / 5;
  for (int f = 0; f < 5; f++) {
    int start = f * fold;
    int end = start + fold;
    if (end > n) end = n;
    double sum = 0.0;
    for (int i = start; i < end; i++) sum += btc[i];
    if (sum == 0.0) return 0;
  }
  return 1;
}
