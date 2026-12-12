#include <assert.h>
static int rebalance_fixed(int notional, int cap) { return notional > cap ? cap : notional; }
int main(void) {
  assert(rebalance_fixed(100, 50) == 50);
  assert(rebalance_fixed(30, 50) == 30);
  assert(rebalance_fixed(0, 100) == 0);
  return 0;
}
