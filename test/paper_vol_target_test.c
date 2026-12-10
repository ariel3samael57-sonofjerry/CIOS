#include <assert.h>
static double pos_size(double cap, double tgt_vol, double asset_vol) { return cap * tgt_vol / asset_vol; }
int main(void) {
  assert(pos_size(10000.0, 0.10, 0.20) == 5000.0);
  assert(pos_size(10000.0, 0.15, 0.30) == 5000.0);
  return 0;
}
