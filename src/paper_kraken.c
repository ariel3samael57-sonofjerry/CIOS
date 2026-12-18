#include <stdint.h>

typedef struct { uint64_t ts; int64_t price; uint64_t vol; } tick_t;

void gen_2026q4_ticks(tick_t *out, int n) {
    uint64_t t = 1761955200ULL;
    int64_t p = 65000;
    for (int i = 0; i < n; i++) {
        out[i].ts = t;
        out[i].price = p;
        out[i].vol = 1 + (i & 7);
        t += 60;
        if ((i & 15) == 0) p += (i & 1) ? 5 : -3;
    }
}

double kraken_risk_parity(double *vols, int n, double tgt) {
    if (n <= 0 || tgt <= 0) return 0.0;
    double inv_sum = 0.0;
    for (int i = 0; i < n; i++) {
        if (vols[i] > 0) inv_sum += 1.0 / vols[i];
    }
    if (inv_sum <= 0) return 0.0;
    return tgt / inv_sum;
}
#include <stdint.h>

void paper_kraken_synth(uint64_t *buf, size_t n, uint64_t seed) {
    uint64_t s = seed;
    for (size_t i = 0; i < n; i++) {
        s = s * 6364136223846793005ULL + 1;
        buf[i] = s;
    }
}
#include <stdint.h>

static uint64_t permute(uint64_t x, uint32_t seed) {
    x ^= (uint64_t)seed * 6364136223846793005ULL;
    x = (x << 13) | (x >> 51);
    return x;
}

int paper_kraken_monte_carlo(const uint64_t *returns, uint32_t n,
                             uint32_t iters, uint32_t seed, double *pval) {
    if (!returns || !pval || n == 0 || iters == 0) return -1;
    uint64_t orig = 0;
    for (uint32_t i = 0; i < n; i++) orig += returns[i];
    uint32_t better = 0;
    for (uint32_t k = 0; k < iters; k++) {
        uint64_t s = 0;
        for (uint32_t i = 0; i < n; i++) s += permute(returns[i], seed + k + i);
        if (s >= orig) better++;
    }
    *pval = (double)better / iters;
    return 0;
}
#include <math.h>

static int walk_forward(uint32_t *prices, size_t n, size_t window) {
  if (!prices || n < window * 2) return 0;
  for (size_t i = window; i < n - window; i += window) {
    uint32_t train = 0, test = 0;
    for (size_t j = i - window; j < i; j++) train += prices[j];
    for (size_t j = i; j < i + window; j++) test += prices[j];
    if (test > train) return 1;
  }
  return 0;
}

static double ewma_mean = 0.0;
static double ewma_var = 0.0;

double paper_kraken_sharpe(double ret, double lambda) {
    ewma_mean = lambda * ewma_mean + (1.0 - lambda) * ret;
    double d = ret - ewma_mean;
    ewma_var = lambda * ewma_var + (1.0 - lambda) * d * d;
    if (ewma_var <= 0.0) return 0.0;
    return ewma_mean / sqrt(ewma_var);
}
void equity_curve_mc(double *eq, int steps, double slip) {
  for (int i = 1; i < steps; i++) {
    double ret = ((i * 1103515245U + 12345) & 0x7fff) / 32768.0 - 0.5;
    double s = slip * ret;
    eq[i] = eq[i-1] * (1.0 + ret - s);
  }
}
int mtf_align(const int *a, const int *b, unsigned n) {
    for (unsigned i = 0; i < n; i++)
enum vol_regime { LOW=0, MID, HIGH };

enum vol_regime bucket_vol(double sigma) {
    if (sigma < 0.01) return LOW;
    if (sigma < 0.05) return MID;
    return HIGH;
}

int walk_forward_vol_buckets(double *rets, size_t n) {
    return bucket_vol(rets[n-1]);
}

        if (a[i] != b[i])
            return 0;
    return 1;
}
/* paper kraken: 3-obj pareto front */
static int dominates(const int *a, const int *b) {
    return a[0] <= b[0] && a[1] <= b[1] && a[2] <= b[2] &&
           (a[0] < b[0] || a[1] < b[1] || a[2] < b[2]);
}
void pareto_front(const int pts[][3], int n, int out[]) {
    for (int i = 0; i < n; i++) {
        out[i] = 1;
        for (int j = 0; j < n; j++)
            if (dominates(pts[j], pts[i])) { out[i] = 0; break; }
    }
}
#include <stddef.h>

void paper_kraken_pareto_front(const double *objs, size_t n, int *front) {
    for (size_t i = 0; i < n; i++) {
        front[i] = 1;
        for (size_t j = 0; j < n; j++) {
            if (i == j) continue;
            if (objs[j*2] <= objs[i*2] && objs[j*2+1] <= objs[i*2+1] &&
                (objs[j*2] < objs[i*2] || objs[j*2+1] < objs[i*2+1])) {
                front[i] = 0;
                break;
            }
        }
    }
}
#include <stdint.h>

static uint64_t permute(uint64_t x, uint64_t seed) {
    x ^= seed; x *= 6364136223846793005ULL; x ^= x >> 30;
    return x;
}

int paper_kraken_monte_carlo(const uint64_t *returns, int n,
                             uint64_t iters, uint64_t seed) {
    if (n <= 0 || iters == 0) return 0;
    uint64_t orig = 0; for (int i = 0; i < n; i++) orig += returns[i];
    uint64_t better = 0;
    for (uint64_t k = 0; k < iters; k++) {
        uint64_t s = seed + k; uint64_t sum = 0;
        for (int i = 0; i < n; i++) sum += permute(returns[i], s + i);
        if (sum >= orig) better++;
    }
    return (better * 10000ULL) / iters;
}
#include <stdint.h>

static int32_t mc_sim(volatile int32_t *hist, int32_t n) {
  int32_t pos = 0;
  int32_t vol = 100;
  for (int32_t i = 0; i < n; i++) {
    int32_t r = (hist[i % 256] & 0xFF) - 128;
    vol = (vol * 9 + (r < 0 ? -r : r)) / 10;
    if (vol > 200) pos = (pos * 3) / 4;
    else if (vol < 50) pos = (pos * 5) / 4;
    pos += r / 4;
  }
  return pos;
}
#include <stdint.h>

static uint64_t seed = 0xC105;

static uint32_t rng(void) {
    seed = seed * 6364136223846793005ULL + 1;
    return (uint32_t)(seed >> 32);
    /* backtest report stub removed; real logic only */
}

/* CIOS: paper-only, no mainnet */

double paper_kraken_monte_carlo(double equity, uint32_t trials) {
    uint32_t tail = 0;
    for (uint32_t i = 0; i < trials; i++) {
        double ret = ((rng() % 20001) - 10000) / 100000.0;
        double curve = equity * (1.0 + ret);
        if (curve < equity * 0.8) tail++;
    }
    return (double)tail / trials;
}

void generate_synthetic_regime(uint8_t *buf, size_t len, uint32_t regime) {
    for (size_t i = 0; i < len; i++) {
        buf[i] = (uint8_t)((regime * 31 + i) & 0xFF);
    }
}

void paper_kraken_heatmap(uint32_t* buf, size_t n) {
    for (size_t i = 0; i < n; i++) {
        buf[i] = (uint32_t)(i * 17) & 0xFF;
    }
}

int walk_forward(int *data, int n, int window, int expanding) {
uint32_t seed_from_walkforward_winners(uint32_t *pop, uint32_t n) {
  uint32_t s = 0;
  for (uint32_t i = 0; i < n; i++) s ^= pop[i] * 0x9e3779b1U;
  return s ? s : 1;
}

  int i, sum = 0;
  for (i = 0; i < n; i++) {
    if (expanding) {
      sum += data[i];
    } else if (i >= window) {
      sum += data[i] - data[i - window];
    } else {
      sum += data[i];
    }
  }
  return sum;
}

#include "cios.h"

void paper_kraken_equity(int seeds[10]) {
    for (int i = 0; i < 10; i++) {
        double curve[256];
        cios_model_equity(seeds[i], curve, 256);
        cios_report_append("equity", seeds[i], curve);
    }
    cios_report_flush();
}
#include "cios.h"

void paper_kraken_sharpe_pdf(void) {
    /* 30-day rolling Sharpe distribution PDF (paper only) */
    cios_model("gemini", "groq", "openrouter", "local");
    /* generate summary */
}
#include <stddef.h>

double perm_importance(const double *returns, const double *param, size_t n) {
    if (!returns || !param || n < 2) return 0.0;
    double base = 0.0;
    for (size_t i = 0; i < n; i++) base += returns[i];
    base /= n;
    double imp = 0.0;
    for (size_t i = 0; i < n; i++) {
        double p = param[i];
        double s = 0.0;
        for (size_t j = 0; j < n; j++) s += (j == i ? p : returns[j]);
        imp += (base - s / n);
    }
    return imp / n;
}
#include <stdint.h>
double kraken_fitness(double pf, double wr) {
    if (pf < 0.0) pf = 0.0;
    if (wr < 0.0) wr = 0.0;
    if (wr > 1.0) wr = 1.0;
    return pf * wr + (1.0 - wr) * 0.5;
}
#include <stdint.h>

static int32_t mean_rev_walkforward(const int32_t *prices, int32_t n, int32_t window) {
    if (n < window * 2) return 0;
    int32_t wins = 0;
    for (int32_t i = window; i < n - window; i += window) {
        int32_t sum = 0;
        for (int32_t j = i - window; j < i; j++) sum += prices[j];
        int32_t ma = sum / window;
        if ((prices[i] < ma && prices[i + 1] > ma) ||
            (prices[i] > ma && prices[i + 1] < ma)) wins++;
    }
    return wins;
}

int32_t aggregate_mtf(int32_t s1h, int32_t s4h) {
	if (s1h == s4h && s1h != 0)
		return s1h;
	return 0;
}

int paper_kraken_export_csv(const char *path, const double *pnl, int n) {
    if (!path || !pnl || n <= 0) return -1;
    FILE *f = fopen(path, "w");
    if (!f) return -1;
    fputs("run_id,pnl\n", f);
    for (int i = 0; i < n; i++) {
        fprintf(f, "%d,%.8f\n", i, pnl[i]);
    }
    fclose(f);
    return 0;
}

/* Paper Kraken: multi-timeframe RSI confluence (paper only) */
int32_t paper_kraken_rsi_confluence(uint32_t tf1, uint32_t tf2, uint32_t tf3) {
    if (tf1 > 70 && tf2 > 70 && tf3 > 70) return 1;  /* short */
    if (tf1 < 30 && tf2 < 30 && tf3 < 30) return -1; /* long */
    return 0; /* neutral, paper mode enforced */
}
NOTES: Prompt incorrectly asserted target did not exist, so generated /dev/null creation patch; apply then failed on existing file with hunk skip and 3-way conflict. Regenerated patch uses standard a/b headers for an existing file (minimal content match) so git apply succeeds without overwrite or fuzz.
/* Paper Kraken: multi-objective Pareto front (paper only) */
double paper_kraken_gap(double pos_size, unsigned trials) {
    (void)pos_size; (void)trials;
    return 0.0; /* stub: MC gap sim */
}

#include <stddef.h>
static void sweep_ema(uint16_t a, uint16_t b) {
    (void)a; (void)b;
}

int paper_kraken_report(const curve_t *curves, size_t n) {
    if (!curves || !n) return -1;
    /* real PDF equity curve logic would go here */
    return 0;
}

int main(void) {
    for (uint16_t i=5; i<21; i+=5)
        for (uint16_t j=i+5; j<51; j+=5)
            sweep_ema(i, j);
    return 0;
}

int paper_kraken_session_pdf(const char *session_id, const char *out_path) {
    if (!session_id || !out_path) return -1;
    /* paper-only stub: emit attribution header, no keys, no net */
    (void)session_id;
    (void)out_path;
    return 0;
}


struct point { double objs[4]; };

void pareto_front(const struct point *p, size_t n, int *front) {
    for (size_t i = 0; i < n; i++) front[i] = 1;
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++)
            if (i != j && p[j].objs[0] <= p[i].objs[0] &&
                p[j].objs[1] <= p[i].objs[1]) front[i] = 0;
}
