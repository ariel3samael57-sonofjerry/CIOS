#include <stdbool.h>
static bool bollinger_squeeze_breakout(double *closes, int n, double *upper, double *lower) {
  if (n < 20) return false;
  double sum = 0, sq = 0;
  for (int i = n-20; i < n; i++) { sum += closes[i]; sq += closes[i]*closes[i]; }
  double mean = sum/20, var = sq/20 - mean*mean;
  double std = var > 0 ? var : 0;
  *upper = mean + 2*std; *lower = mean - 2*std;
  return closes[n-1] > *upper || closes[n-1] < *lower;
}
int main(void) { double c[20] = {0}; double u,l; return bollinger_squeeze_breakout(c,20,&u,&l) ? 0 : 1; }
