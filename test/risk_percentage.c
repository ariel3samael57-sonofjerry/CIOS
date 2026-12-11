#include <assert.h>
static int pct_size(int equity, int pct) { return equity * pct / 100; }
int main(void) {
  assert(pct_size(10000, 2) == 200);
  assert(pct_size(5000, 10) == 500);
  return 0;
}
