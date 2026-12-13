#include <stdint.h>
static int mean_reversion_eth_1h_session(int64_t *prices, int n, int *signals) {
  if (!prices || !signals || n < 20) return 0;
  int count = 0;
  for (int i = 20; i < n; ++i) {
    int64_t sum = 0;
    for (int j = i-20; j < i; ++j) sum += prices[j];
    int64_t ma = sum / 20;
    int hour = (i % 24);
    if (hour < 9 || hour > 16) continue; /* session filter */
    if (prices[i] > ma * 102 / 100) { signals[i] = -1; ++count; }
    else if (prices[i] < ma * 98 / 100) { signals[i] = 1; ++count; }
  }
  return count;
}
