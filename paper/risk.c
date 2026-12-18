#include <stddef.h>

double cios_paper_risk_beta(const double *asset, const double *mkt, size_t n, size_t w) {
    if (n < w || w < 2) return 0.0;
    double sum_a = 0.0, sum_m = 0.0, sum_am = 0.0, sum_mm = 0.0;
    for (size_t i = n - w; i < n; ++i) {
        sum_a += asset[i];
        sum_m += mkt[i];
    }
    double ma = sum_a / w, mm = sum_m / w;
    for (size_t i = n - w; i < n; ++i) {
        double da = asset[i] - ma;
        double dm = mkt[i] - mm;
        sum_am += da * dm;
        sum_mm += dm * dm;
    }
    return sum_mm > 0.0 ? sum_am / sum_mm : 0.0;
}
#include <stdint.h>

bool multi_tf_ema_aligned(long ema_fast, long ema_mid, long ema_slow) {
    if (ema_fast > ema_mid && ema_mid > ema_slow) return true;
    if (ema_fast < ema_mid && ema_mid < ema_slow) return true;
    return false;
}

double paper_risk_atr_mult(double atr, double vol) {
    if (vol <= 0.0) return 2.0;
    double m = 1.5 + (atr / vol) * 0.5;
    if (m < 1.0) m = 1.0;
    if (m > 4.0) m = 4.0;
    return m;
}
double conditional_var(double *losses, int n, double alpha) {
    double sum = 0.0; int cnt = 0;
/* paper-only max drawdown circuit breaker stub */
int paper_risk_max_drawdown_breaker(uint64_t current_dd) {
    (void)current_dd;
    return 0;
}

    for (int i = 0; i < n; i++) {
        if (losses[i] >= alpha) { sum += losses[i]; cnt++; }
    }
    return cnt ? sum / cnt : 0.0;
}
#include <stdint.h>

int32_t paper_risk_partial_profit(int32_t pos, int32_t pct) {
    if (pct <= 0 || pct > 100) return 0;
    return (pos * pct) / 100;
}

static uint64_t session_vol = 0;

uint64_t paper_risk_volume(uint64_t delta, uint64_t sess_limit) {
    if (session_vol + delta > sess_limit)
        return sess_limit - session_vol;
    session_vol += delta;
    return delta;
}
#include <stddef.h>

double conditional_var_95(const double *losses, size_t n) {
    if (n == 0) return 0.0;
    size_t idx = (size_t)(n * 0.95);
    if (idx >= n) idx = n - 1;
    double sum = 0.0;
    size_t cnt = 0;
    for (size_t i = idx; i < n; ++i) { sum += losses[i]; ++cnt; }
    return cnt ? sum / cnt : losses[idx];
}
#include <stdbool.h>

bool paper_partial_close(double pos, double frac) {
    if (frac <= 0.0 || frac > 1.0) return false;
    double close_sz = pos * frac;
    if (close_sz <= 0.0) return false;
    /* paper only: update virtual position */
    return true;
}
double atr_percent(double h, double l, double c, double pc) {
  double tr = h - l;
  if (tr < c - pc) tr = c - pc;
  if (tr < pc - l) tr = pc - l;
  if (tr < 0) tr = -tr;
  return (tr / c) * 100.0;
}
#include <stdbool.h>

bool paper_risk_check_drawdown(double dd, double max_dd) {
    if (dd >= max_dd) {
        return true;
    }
    return false;
}
#include <stdint.h>

static uint32_t rng(uint32_t *s) {
    *s = *s * 1664525u + 1013904223u;
    return *s;
}

double paper_monte_carlo_drawdown(const double *rets, int n, int paths) {
    uint32_t s = 0x12345678u;
    double max_dd = 0.0;
    for (int p = 0; p < paths; p++) {
        double eq = 1.0, peak = 1.0, dd = 0.0;
        for (int i = 0; i < n; i++) {
            eq *= 1.0 + rets[i] + ((rng(&s) / 4294967296.0) - 0.5) * 0.01;
            if (eq > peak) peak = eq;
            if ((peak - eq) / peak > dd) dd = (peak - eq) / peak;
        }
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

double paper_max_drawdown(double equity, double peak) {
    if (peak <= 0.0) return 0.0;
    double dd = (peak - equity) / peak;
    if (dd > 0.20) dd = 0.20;
    return dd;
}

int paper_scale_profit(double pnl, double pos, double thresh) {
    if (pnl <= 0 || pos <= 0) return 0;
    if (pnl < thresh) return 0;
    return (int)(pos * 0.5);
}

double paper_vwap_dev(const double *prices, const double *vols, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) { pv += prices[i] * vols[i]; v += vols[i]; }
    double vwap = v > 0.0 ? pv / v : 0.0;
    double dev = 0.0;
    for (size_t i = 0; i < n; i++) dev += (prices[i] - vwap) * vols[i];
    return v > 0.0 ? dev / v : 0.0;
}

double paper_kelly(double p, double b) {
    if (b <= 0.0) return 0.0;
    return p - (1.0 - p) / b;
}
