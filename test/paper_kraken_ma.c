#include <stdio.h>
int walk_forward_ma(double *p, int n) {
  if (n < 2) return 0;
  double ma1 = (p[n-2] + p[n-1]) / 2;
  double ma2 = p[n-1];
  return ma2 > ma1 ? 1 : -1;
}
int main(void) {
  double prices[3] = {10.0, 11.0, 12.0};
  printf("%d\n", walk_forward_ma(prices, 3));
  return 0;
}
