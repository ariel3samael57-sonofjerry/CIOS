#include <stdint.h>
int walkforward_paper_breakout(uint64_t *prices, uint64_t *vols, int n) {
  int wins = 0;
  for (int i = 20; i < n; i++) {
    if (vols[i] > vols[i-1] && prices[i] > prices[i-20]) wins++;
  }
  return wins;
}
