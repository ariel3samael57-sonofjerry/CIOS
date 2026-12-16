#include <assert.h>

static double paper_position_size(double equity, double vol, double target_vol) {
    if (vol <= 0.0) return 0.0;
    return equity * (target_vol / vol);
}

int main(void) {
    assert(paper_position_size(10000.0, 0.02, 0.01) == 5000.0);
    assert(paper_position_size(10000.0, 0.0, 0.01) == 0.0);
    assert(paper_position_size(10000.0, 0.05, 0.01) == 2000.0);
    return 0;
}
int test_fixed_fractional() {
  double bal = 10000.0;
  double risk = 0.01;
  double dist = 50.0;
  double price = 100.0;
  double size = (bal * risk) / dist;
  if (size * price > bal * risk * 1.0001) return 1;
  return 0;
}
