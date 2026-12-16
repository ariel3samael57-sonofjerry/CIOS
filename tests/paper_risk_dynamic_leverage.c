#include <assert.h>
static int vol_regime(double v) { return v > 0.3 ? 2 : v > 0.1 ? 1 : 0; }
static double dyn_lev(int r) { return r == 2 ? 1.0 : r == 1 ? 2.0 : 5.0; }
int main(void) {
  assert(vol_regime(0.05) == 0 && dyn_lev(0) == 5.0);
  assert(vol_regime(0.2) == 1 && dyn_lev(1) == 2.0);
  assert(vol_regime(0.5) == 2 && dyn_lev(2) == 1.0);
  return 0;
}
