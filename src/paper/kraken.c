#include <stdint.h>

double paper_kraken_kelly(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>
static int walk_rsi(double *prices, int n, double lo, double hi) {
static pareto_front evolve_sharpe_pf(double *sharpe, double *pf, size_t n) {
    pareto_front f = {0};
    for (size_t i = 0; i < n; i++) {
        if (sharpe[i] > 0.0 && pf[i] > 1.0)
            f.points[f.count++] = (point){sharpe[i], pf[i]};
    }
    return f;
}

  (void)prices; (void)n; (void)lo; (void)hi;
  return 0;
}
int paper_kraken_rsi_sweep(double *p, int len) {
  return walk_rsi(p, len, 30.0, 70.0);
}
int kraken_permute_test(const double *rets, int n, int iters) {
  double orig = 0.0; for (int i=0;i<n;i++) orig += rets[i];
  int better = 0;
  for (int k=0;k<iters;k++) {
    double p = 0.0; for (int i=0;i<n;i++) p += rets[(i+k)%n];
    if (p > orig) better++;
  }
  return better;
}
#include <stdint.h>

double paper_kraken_meanrev_adx(const double *prices, size_t n, double adx) {
    if (!prices || n < 2 || adx < 0.0) return 0.0;
    double sum = 0.0;
    for (size_t i = 1; i < n; ++i) {
        double ret = prices[i] - prices[i-1];
        if (adx > 25.0) {
            if (ret < 0.0) sum += -ret;
        } else {
            if (ret > 0.0) sum += ret;
        }
    }
    return sum / (double)n;
}

static uint32_t rebalance_periods[] = {1, 4, 12, 52};

int kraken_walkforward(uint32_t steps, uint32_t *freq_out) {
    if (!freq_out || steps == 0) return -1;
    uint32_t idx = steps % 4;
    *freq_out = rebalance_periods[idx];
    return 0;
}
#include <math.h>
double equity_kurtosis(double *curve, int n) {
  if (n < 4) return 0.0;
  double m = 0.0, v = 0.0, k = 0.0;
  for (int i = 0; i < n; i++) m += curve[i];
  m /= n;
  for (int i = 0; i < n; i++) v += (curve[i] - m) * (curve[i] - m);
  v /= n;
  for (int i = 0; i < n; i++) k += pow((curve[i] - m) / sqrt(v), 4);
  return k / n - 3.0;
}
#include <stdint.h>

uint64_t kraken_sim_slippage(uint64_t depth, uint64_t size) {
    if (size > depth) return size - depth;
    return 0;
}
void paper_kraken_sim_latency(int ms) {
    volatile unsigned long i = 0;
static uint32_t prng(uint32_t *s) {
  *s = *s * 1664525u + 1013904223u;
  return *s;
}

    for (; i < (unsigned long)ms * 10000UL; i++);
}
#include <stdint.h>

void paper_kraken_synth_orderbook(uint64_t *bids, uint64_t *asks, size_t n) {
    for (size_t i = 0; i < n; i++) {
        bids[i] = 100000 + (i * 10);
        asks[i] = 100010 + (i * 10);
    }
}
