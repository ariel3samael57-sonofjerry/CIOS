#include <stdint.h>
static double rsi(uint64_t closes[], size_t n) {
  if (n < 2) return 50.0;
  double gain = 0, loss = 0;
  for (size_t i = 1; i < n; i++) {
    double d = closes[i] - closes[i-1];
    if (d > 0) gain += d; else loss -= d;
  }
  double rs = gain / (loss ? loss : 1);
  return 100 - 100 / (1 + rs);
}
int main(void) { return 0; }
