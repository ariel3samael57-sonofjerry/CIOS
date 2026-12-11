#include <stdbool.h>
static bool regime_ok(int price, int ma) { return price > ma; }
int walk_forward_test(int *prices, int n, int window) {
  int wins = 0;
  for (int i = window; i < n; i++) {
    if (regime_ok(prices[i], prices[i-window]) && prices[i] < prices[i-1]) wins++;
  }
  return wins;
}
