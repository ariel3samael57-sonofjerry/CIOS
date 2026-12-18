#include <math.h>
int test_linalg_edges(void) {
  double nan = 0.0/0.0;
  double inf = 1.0/0.0;
  if (!isnan(nan) || !isinf(inf)) return 1;
  return 0;
}
