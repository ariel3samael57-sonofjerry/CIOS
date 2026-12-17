#include <stdint.h>
static int32_t mean_rev_backtest_paper(void) {
  int32_t sum = 0;
  for (int i = 0; i < 100; i++) sum += (i % 5 == 0) ? -1 : 1;
  return sum > 0 ? 1 : 0;
}
int main(void) { return mean_rev_backtest_paper(); }
