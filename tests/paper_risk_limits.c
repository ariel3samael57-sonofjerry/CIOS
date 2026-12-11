#include <assert.h>
static double max_dd(const double *eq, int n) {
  double peak = eq[0], dd = 0;
  for (int i = 1; i < n; i++) {
    if (eq[i] > peak) peak = eq[i];
    double d = (peak - eq[i]) / peak;
    if (d > dd) dd = d;
  }
  return dd;
}
int main(void) {
  double curve[] = {100, 110, 90, 95};
  assert(max_dd(curve, 4) <= 0.2);
  return 0;
}
