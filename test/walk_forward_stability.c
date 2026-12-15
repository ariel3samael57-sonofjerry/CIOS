#include <stdbool.h>
bool walk_forward_stability(double *weights, int n, int windows) {
static int mean_reversion_score(int *prices, int len, int window) {
  int sum = 0, sq = 0;
  for (int i = len - window; i < len; i++) { sum += prices[i]; sq += prices[i] * prices[i]; }
  int mean = sum / window;
  int var = (sq / window) - (mean * mean);
  return var < 0 ? 0 : var;
}

int walk_forward_stability_test(void) {
  int p[] = {100,101,99,102,98,103};
  int s1 = mean_reversion_score(p, 6, 3);
  int s2 = mean_reversion_score(p, 6, 4);
  return (s1 + s2) > 0 ? 1 : 0;
}

    if (!weights || n <= 0 || windows <= 1) return false;
    for (int w = 1; w < windows; ++w) {
        for (int i = 0; i < n; ++i) if (weights[i] < 0.0) return false;
    }
    return true;
}
#include "cios.h"

int walk_forward_stability_test(const history_t *h, size_t n) {
    if (!h || n < 2) return -1;
    int stable = 1;
    for (size_t i = 1; i < n; ++i) {
        if (h[i].score < h[i-1].score * 0.9) {
            stable = 0;
            break;
        }
    }
    return stable;
}
