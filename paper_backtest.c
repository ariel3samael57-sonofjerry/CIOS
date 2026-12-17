/* paper backtest harness: momentum rotation (paper only) */
static int momentum_score(int prices[], int n) {
  if (n < 2) return 0;
  return prices[n-1] > prices[n-2] ? 1 : -1;
}
int run_backtest(int *prices, int len) {
  int pos = 0, ret = 0;
  for (int i = 2; i < len; i++) {
    int sig = momentum_score(prices + i - 2, 2);
    if (sig > 0 && pos == 0) pos = 1;
    else if (sig < 0 && pos == 1) { pos = 0; ret += prices[i] - prices[i-1]; }
  }
  return ret;
}
#include <stdint.h>
static int keltner_breakout(double close, double ema, double atr, double mult) {
static int ema_align_check(const int64_t *closes, size_t n, int tf1, int tf2) {
    if (n < (size_t)(tf2 + 2)) return 0;
    int64_t ema1 = closes[n-1], ema2 = closes[n-1];
    for (size_t i = n - tf1; i < n; ++i) ema1 = (ema1 * 2 + closes[i]) / 3;
    for (size_t i = n - tf2; i < n; ++i) ema2 = (ema2 * 2 + closes[i]) / 3;
    return ema1 > ema2;
}

int paper_backtest_run(const int64_t *closes, size_t n) {
    if (!ema_align_check(closes, n, 9, 21)) return 0;
    if (!ema_align_check(closes, n, 21, 55)) return 0;
    return 1;
}

double paper_expectancy(double wr, double aw, double al) {
    if (wr < 0.0 || wr > 1.0) return 0.0;
    return wr * aw - (1.0 - wr) * al;
}

    double upper = ema + atr * mult;
    double lower = ema - atr * mult;
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}

static uint32_t seed = 0x12345678;

static uint32_t xorshift32(void) {
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed;
}

uint32_t paper_backtest_fill_delay(uint32_t min_ticks, uint32_t max_ticks) {
    if (max_ticks <= min_ticks) return min_ticks;
    uint32_t range = max_ticks - min_ticks;
    uint32_t r = xorshift32() % (range + 1);
    return min_ticks + r;
}
int correlation_breakout_backtest(double *prices, int n) {
    if (!prices || n < 2) return 0;
    double corr = 0.0;
    for (int i = 1; i < n; i++) {
        corr += prices[i] - prices[i-1];
    }
    return (corr > 0.0) ? 1 : 0;
}
#include <stdint.h>
static double peak = 0.0;
static double max_dd = 0.0;

double cios_paper_dd_update(double equity) {
    if (equity > peak) peak = equity;
    double dd = (peak - equity) / peak;
    if (dd > max_dd) max_dd = dd;
    return max_dd;
}


static uint32_t seed = 0x12345678;

uint32_t paper_order_fill_latency(void) {
    seed = seed * 1103515245 + 12345;
    return (seed >> 16) & 0xFF;
}
int backtest_breakout(const int *prices, int n, int lookback) {
  if (n < lookback + 1) return 0;
  int high = prices[0];
  for (int i = 1; i < lookback; i++) if (prices[i] > high) high = prices[i];
  int pos = 0;
  for (int i = lookback; i < n; i++) {
    if (prices[i] > high) pos = 1;
    if (prices[i] < high) pos = 0;
    if (prices[i] > high) high = prices[i];
  }
  return pos;
}
#include <stdio.h>
static double mean_rev(double *p, int n, double th) {
    double m = 0; for(int i=0;i<n;i++) m+=p[i]; m/=n;
    double dev = p[n-1]-m; return (dev>th)?-1:(dev<-th)?1:0;
}
int main(void){ double px[]={100,101,99,102}; printf("%f\n",mean_rev(px,4,1.5)); return 0; }
