int kraken_pareto_fitness(int *front, int n) {
  int best = 0;
  for (int i = 0; i < n; i++) {
    if (front[i] > best) best = front[i];
  }
  return best;
}
#include <stdint.h>

static int ema_cross_walkforward(const int32_t *prices, int n, int fast, int slow) {
    if (n < slow) return 0;
    int32_t ef = prices[0], es = prices[0];
    for (int i = 1; i < n; ++i) {
        ef = (ef * (fast-1) + prices[i]) / fast;
        es = (es * (slow-1) + prices[i]) / slow;
        if (i >= slow && ef > es && (i==slow || (prices[i-1]* (fast-1) + prices[i-2]) / fast <= (prices[i-1]*(slow-1)+prices[i-2])/slow))
            return 1;
    }
    return 0;
}
#include <stddef.h>

double rolling_corr(const double *x, const double *y, size_t n, size_t w) {
    if (n < w || w < 2) return 0.0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0, sumy2 = 0;
    for (size_t i = 0; i < w; ++i) {
        sumx += x[i]; sumy += y[i];
        sumxy += x[i]*y[i]; sumx2 += x[i]*x[i]; sumy2 += y[i]*y[i];
    }
    double mx = sumx/w, my = sumy/w;
    double cov = sumxy - w*mx*my;
    double vx = sumx2 - w*mx*mx, vy = sumy2 - w*my*my;
    if (vx <= 0 || vy <= 0) return 0.0;
    return cov / (vx > vy ? vx : vy); /* normalized */
}
#include "cios.h"

int walk_forward_meanrev(const double *px, size_t n, size_t w, double *pnl) {
    if (!px || !pnl || n < w*2) return -1;
    for (size_t i = w; i < n; i += w) {
        double m = 0.0;
        for (size_t j = i-w; j < i; j++) m += px[j];
        m /= w;
        pnl[i] = (px[i] - m) * -1.0; /* mean-reversion */
    }
    return 0;
}
#include <stdint.h>
static int regime_gate(int64_t price, int64_t vol) { return vol > 1000 && price > 0; }
int dual_ma_crossover(int64_t *prices, int n, int short_w, int long_w) {
  if (n < long_w || !regime_gate(prices[n-1], 1200)) return 0;
  int64_t s = 0, l = 0;
  for (int i = n-short_w; i < n; i++) s += prices[i];
  for (int i = n-long_w; i < n; i++) l += prices[i];
  int64_t ma_s = s / short_w, ma_l = l / long_w;
  return (ma_s > ma_l) ? 1 : (ma_s < ma_l) ? -1 : 0;
}
#include <stdint.h>
#include <stddef.h>

void paper_kraken_synth(uint64_t *buf, size_t len, uint64_t seed, uint32_t rarity) {
    uint64_t s = seed;
    for (size_t i = 0; i < len; i++) {
        s = s * 6364136223846793005ULL + 1;
        buf[i] = (s >> 32) & 0xFFFF;
        if ((s % rarity) == 0) {
            buf[i] |= 0x8000000000000000ULL;
            buf[i] += (s >> 16) & 0xFFFF;
        }
    }
}
#include <stdint.h>

static uint32_t lcg(uint32_t *s) { *s = *s * 1664525u + 1013904223u; return *s; }

double paper_kraken_monte_carlo_bootstrap(uint32_t runs, uint32_t seed) {
    uint32_t state = seed ? seed : 42u;
    double sum = 0.0;
    for (uint32_t i = 0; i < runs; i++) {
        uint32_t r = lcg(&state) % 10000u;
        sum += (double)r / 10000.0;
    }
    return sum / (double)runs;
}
/* paper-only bootstrap backtest validator */
#include <stdint.h>
int pareto_dominates(const int *a, const int *b, size_t dims) {
    int better = 0, worse = 0;
    for (size_t i = 0; i < dims; i++) {
        if (a[i] < b[i]) better = 1;
        else if (a[i] > b[i]) worse = 1;
    }
    return better && !worse;
}


static uint64_t kraken_bootstrap(uint64_t *returns, size_t n, uint32_t iters) {
    uint64_t sum = 0;
    for (uint32_t i = 0; i < iters; i++) {
        uint64_t s = 0;
        for (size_t j = 0; j < n; j++) {
            size_t idx = (size_t)((i * 6364136223846793005ULL + j) % n);
            s += returns[idx];
        }
        if (s > sum) sum = s;
    }
    return sum;
}
void paper_kraken_report(const param_set_t *sets, size_t n) {
    if (n > 50) n = 50;
    for (size_t i = 0; i < n; i++) {
        emit_pdf_line(sets[i].params, sets[i].score);
    }
    finalize_pdf();
}
#include <stdint.h>
static double mean(double *x, int n) {
  double s = 0.0; for (int i = 0; i < n; i++) s += x[i]; return s / n;
}
double bootstrap_ci(double *ret, int n, int B, double alpha) {
  if (n <= 0 || B <= 0) return 0.0;
  double m = mean(ret, n);
  int below = 0;
  for (int b = 0; b < B; b++) {
    double s = 0.0;
    for (int i = 0; i < n; i++) {
      uint32_t idx = (b * 6364136223846793005ULL + i) & (n - 1);
      s += ret[idx];
    }
    if (s / n < m) below++;
  }
  return (double)below / B < alpha ? m : 0.0;
}
#include <stdint.h>

static int cointegrate(double *x, double *y, size_t n, double *beta) {
    if (n < 2) return 0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (size_t i = 0; i < n; i++) {
        sumx += x[i]; sumy += y[i];
        sumxy += x[i]*y[i]; sumx2 += x[i]*x[i];
    }
    *beta = (n*sumxy - sumx*sumy) / (n*sumx2 - sumx*sumx);
    return 1;
}

int backtest_pairs(double *px, double *py, size_t len) {
    double beta;
    if (!cointegrate(px, py, len, &beta)) return 0;
    return (beta > 0.5 && beta < 2.0) ? 1 : 0;
}
#include <stdint.h>

uint64_t drawdown_recovery_time(double peak, double trough, double rate) {
    if (mdd < 0.0) mdd = 0.0;
    if (rate <= 0.0 || trough >= peak) return 0;
    double dd = peak - trough;
    return (uint64_t)(dd / rate);
}

static uint64_t mc_seed = 0x123456789abcdef0ULL;

static uint64_t mc_rand(void) {
    mc_seed = mc_seed * 6364136223846793005ULL + 1;
    return mc_seed;
}

void paper_kraken_pareto(void) {
}

/* ensure exactly one definition; no duplicate symbols */
