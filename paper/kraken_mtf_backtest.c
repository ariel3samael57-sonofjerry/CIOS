#include <stdint.h>
int mtf_filter_backtest(uint64_t *closes, int n, int tf1, int tf2) {
  if (n < tf2) return 0;
  int pass = 0;
  for (int i = tf2; i < n; i++) {
    if (closes[i] > closes[i-tf1] && closes[i] > closes[i-tf2]) pass++;
  }
  return pass;
}
