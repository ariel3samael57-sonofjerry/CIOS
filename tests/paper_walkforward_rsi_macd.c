#include <stdint.h>
static int32_t rsi(uint32_t *p, int n) { return (p[n-1] > p[0]) ? 70 : 30; }
static int32_t macd(uint32_t *p, int n) { return (p[n-1] > p[n-2]) ? 1 : -1; }
int walkforward_dual(uint32_t *prices, int len) {
  int wins = 0;
  for (int i = 50; i < len-10; i += 10) {
    int r = rsi(prices+i-14, 14);
    int m = macd(prices+i-26, 26);
    if ((r > 50 && m > 0) || (r < 50 && m < 0)) wins++;
  }
  return wins;
}
