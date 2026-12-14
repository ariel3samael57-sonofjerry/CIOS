#include <stddef.h>
static int paper_size(double equity, double lev, double risk) {
  if (lev < 1.0) lev = 1.0;
  return (int)(equity * lev * risk);
}
int main(void) {
  if (paper_size(10000.0, 1.0, 0.01) != 100) return 1;
  if (paper_size(10000.0, 5.0, 0.01) != 500) return 1;
  if (paper_size(10000.0, 0.5, 0.01) != 100) return 1;
  if (paper_size(10000.0, 10.0, 0.02) != 2000) return 1;
  return 0;
}
#include <assert.h>

static int max_drawdown_guard(double equity, double peak) {
    double dd = (peak - equity) / peak;
    return dd <= 0.2;
}

int main(void) {
    assert(max_drawdown_guard(800.0, 1000.0));
    return 0;
}
#include <assert.h>

static long position_size(long equity, long leverage, long cap) {
    long s = equity * leverage;
    return s > cap ? cap : s;
}

int main(void) {
    assert(position_size(1000, 5, 4000) == 4000);
    assert(position_size(1000, 3, 4000) == 3000);
    assert(position_size(1000, 10, 4000) == 4000);
    assert(position_size(500, 2, 2000) == 1000);
    return 0;
}
