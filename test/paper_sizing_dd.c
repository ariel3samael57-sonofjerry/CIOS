#include <assert.h>
static int pos_size(double equity, double dd_cap, double risk) {
  if (equity <= 0 || dd_cap <= 0) return 0;
  double max_risk = equity * dd_cap;
  return (int)(max_risk / risk);
}
int main(void) {
  assert(pos_size(10000, 0.1, 50) == 20);
  assert(pos_size(10000, 0.05, 100) == 5);
  assert(pos_size(5000, 0.2, 200) == 5);
  assert(pos_size(0, 0.1, 50) == 0);
  return 0;
}
