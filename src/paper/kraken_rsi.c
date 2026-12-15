#include <stdint.h>
static double rsi_div(double *p, int n, int p1, int p2) {
bool kraken_rsi_filter(double rsi, double overbought, double oversold) {
    if (rsi >= overbought || rsi <= oversold) return true;
    return false;
}

static int rsi_divergence(const int32_t *prices, int n) {
    if (n < 14) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (int i = 1; i < 15; i++) {
        int32_t d = prices[i] - prices[i-1];
        if (d > 0) sum_gain += d; else sum_loss -= d;
    }
    int32_t rs = sum_loss ? (sum_gain * 100) / sum_loss : 100;
    int32_t rsi = 100 - (10000 / (rs + 100));
    return (rsi < 30) ? 1 : 0;
}

  if (n < 20) return 0.0;
  double ch = p[p2] - p[p1];
  double rs = 50.0 + (ch > 0 ? 30.0 : -30.0);
  return rs;
}
int kraken_rsi_div_scan(double *prices, int len, int *out) {
  if (len < 30) return 0;
  *out = (rsi_div(prices, len, len-20, len-10) > 70.0 &&
          rsi_div(prices, len, len-10, len-1) < 30.0) ? 1 : 0;
  return 1;
}
/* paper-only RSI divergence scanner */
static int rsi_divergence(const double *p, int n, double *out) {
  if (n < 14) return 0;
  double avg_gain = 0, avg_loss = 0;
  for (int i = 1; i < 15; i++) {
    double d = p[i] - p[i-1];
    if (d > 0) avg_gain += d; else avg_loss -= d;
  }
  double rs = avg_gain / (avg_loss ? avg_loss : 1);
  double rsi = 100 - 100 / (1 + rs);
  *out = rsi > 70 || rsi < 30 ? 1 : 0;
  return 1;
}
#include <stdint.h>

static double rsi(const double *p, int n, int period) {
    if (n < period + 1) return 50.0;
    double up = 0, down = 0;
    for (int i = 1; i <= period; i++) {
        double d = p[i] - p[i-1];
        if (d > 0) up += d; else down -= d;
    }
    double rs = up / (down + 1e-9);
    return 100.0 - 100.0 / (1.0 + rs);
}

int detect_rsi_divergence(const double *prices, int len) {
    if (len < 20) return 0;
    double r1 = rsi(prices, len-5, 14);
    double r2 = rsi(prices, len, 14);
    if ((prices[len-5] > prices[len-1]) && (r1 < r2)) return 1;
    if ((prices[len-5] < prices[len-1]) && (r1 > r2)) return -1;
    return 0;
}
#include <stdint.h>

/* paper-only RSI mean-reversion filter for evolve candidates */
  // TODO: implement multi-tf scan
int32_t cios_rsi_filter(uint32_t rsi, uint32_t lo, uint32_t hi) {
    if (rsi < lo) return 1;  /* mean-reversion long */
    if (rsi > hi) return -1; /* mean-reversion short */
    return 0;
    /* stub only */
}
