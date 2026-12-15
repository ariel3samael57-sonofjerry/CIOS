#include <stdbool.h>

bool walkforward_aggregate(const double *returns, int n, double *out) {
    if (!returns || n < 2 || !out) return false;
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += returns[i];
        if (i > 0 && returns[i] < returns[i-1]) sum *= 0.5;
    }
    *out = sum / n;
    return true;
}

int main(void) {
    double r[] = {0.1, 0.2, -0.05, 0.3};
    double out;
    if (!walkforward_aggregate(r, 4, &out)) return 1;
    return (out > 0.0) ? 0 : 1;
}
#include <stdbool.h>
static bool regime_ok(int price, int ma) { return price > ma; }
int walk_forward_test(int *prices, int n, int window) {
  int wins = 0;
  for (int i = window; i < n; i++) {
    if (regime_ok(prices[i], prices[i-window]) && prices[i] < prices[i-1]) wins++;
  }
  return wins;
}
