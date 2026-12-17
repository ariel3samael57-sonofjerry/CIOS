#include <stdio.h>
int walk_forward_stability(double* corr, size_t n) {
  if (!corr || n < 2) return 0;
  double sum = 0.0;
  for (size_t i = 1; i < n; ++i) sum += corr[i] - corr[i-1];
  return (sum / (n-1)) > 0.1 ? 1 : 0;
}
int main(void) { double c[] = {0.1,0.3,0.2}; return walk_forward_stability(c,3); }
