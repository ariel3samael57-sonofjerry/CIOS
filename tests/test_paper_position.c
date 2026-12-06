#include "../risk.h"
int test_leverage_caps(void) {
  return paper_position_size(1.0, 2) == 50 && paper_position_size(5.0, 10) == 200 ? 0 : 1;
}
