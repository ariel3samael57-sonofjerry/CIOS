#include <stdint.h>

static double rsi(uint64_t closes[], size_t n) {
  if (n < 15) return 50.0;
  double avg_gain = 0, avg_loss = 0;
  for (size_t i = 1; i < 15; i++) {
    double d = closes[i] - closes[i-1];
    if (d > 0) avg_gain += d; else avg_loss -= d;
  }
  double rs = avg_gain / (avg_loss ? avg_loss : 1);
  return 100 - 100 / (1 + rs);
}

double paper_kraken_rsi_div_btcusdt(uint64_t closes[], size_t n) {
  if (n < 30) return 0.0;
  double r1 = rsi(closes, 15);
  double r2 = rsi(closes + n - 15, 15);
  return (r1 > 70 && r2 < 30) ? 1.0 : 0.0;
}
