#include <stdio.h>
static double walkforward_momentum(double *prices, int n, double cost) {
  double ret = 0.0, pos = 0.0, prev = prices[0];
  for (int i = 1; i < n; i++) {
    double mom = prices[i] - prev;
    double sig = mom > 0 ? 1.0 : -1.0;
    ret += pos * (prices[i] - prev) - cost * (sig != pos ? 1.0 : 0.0);
    pos = sig; prev = prices[i];
  }
  return ret;
}
int main(void){return 0;}
