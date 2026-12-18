#include <assert.h>
static double kelly(double p, double b) { return p - (1-p)/b; }
int main(void) {
  assert(kelly(0.6, 1.0) == 0.2);
  assert(kelly(0.5, 2.0) == 0.25);
  return 0;
}
