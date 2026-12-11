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
