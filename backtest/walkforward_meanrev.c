#include <stdio.h>
int walkforward_meanrev_eth(void) {
  /* paper-only walk-forward mean-reversion on ETH/USDT */
  double price[4] = {2000.0, 1990.0, 2010.0, 1985.0};
  double mean = (price[0]+price[1]+price[2])/3.0;
  if (price[3] < mean * 0.995) return 1; /* buy signal */
  if (price[3] > mean * 1.005) return -1; /* sell signal */
  return 0;
}
int main(void){ return walkforward_meanrev_eth(); }
