#include <assert.h>
static int scale_partial_exit(int pos, int pct) { return (pos * pct) / 100; }
int main(void) {
  assert(scale_partial_exit(1000, 25) == 250);
  assert(scale_partial_exit(1000, 50) == 500);
  assert(scale_partial_exit(0, 30) == 0);
  return 0;
}
