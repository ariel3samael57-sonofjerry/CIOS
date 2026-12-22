#include <assert.h>
static double max_dd(double *eq, int n, double lev) {
  double peak = eq[0]*lev, dd = 0;
  for (int i = 1; i < n; i++) {
    double v = eq[i]*lev;
    if (v > peak) peak = v;
    double d = (peak - v) / peak;
    if (d > dd) dd = d;
  }
  return dd;
}
int main(void) {
  double e[] = {100,90,110,80};
  assert(max_dd(e,4,1.0) == 0.2727272727272727);
  assert(max_dd(e,4,2.0) == 0.2727272727272727);
  return 0;
}
