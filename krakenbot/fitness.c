#include <math.h>
  if (n < k) return 0.0;
  double mn = rsi[n-k], mx = rsi[n-k];
  for (int i = n-k+1; i < n; i++) {
    if (rsi[i] < mn) mn = rsi[i];
    if (rsi[i] > mx) mx = rsi[i];
  }
  double rng = mx - mn;
  return rng > 0 ? (rsi[n-1] - mn) / rng : 0.0;
}

double stoch_rsi(const double *rsi, int n, int k) {
#include <stdint.h>
#include "fitness.h"

double fitness_paper(double pnl, double dd, uint32_t trades) {
    if (trades == 0) return 0.0;
    double risk = (dd > 0.0) ? (pnl / dd) : pnl;
    return risk * (1.0 - (1.0 / (double)trades));
}

double fitness_max_drawdown(const double *equity, size_t n) {
    if (!equity || n < 2 || !(equity[0] > 0.0)) return 0.0;
    double peak = equity[0], max_dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        double e = equity[i];
        if (!isfinite(e)) return 0.0;
        if (e > peak) {
            peak = e;
        } else if (peak > 0.0) {
            double dd = (peak - e) / peak;
            if (dd > max_dd) max_dd = dd;
        }
    }
    return max_dd > 1.0 ? 1.0 : max_dd;
}

static double clamp_calmar(double v) {
    if (v > FITNESS_CALMAR_CAP) return FITNESS_CALMAR_CAP;
    if (v < -FITNESS_CALMAR_CAP) return -FITNESS_CALMAR_CAP;
    return v;
}

double fitness_calmar(const double *equity, size_t n, double periods_per_year) {
    if (!equity || n < 2 || !(periods_per_year > 0.0)) return 0.0;
    double start = equity[0], end = equity[n - 1];
    if (!(start > 0.0) || !(end > 0.0) || !isfinite(end)) return 0.0;
    double years = (double)(n - 1) / periods_per_year;
    double total = end / start;
    double ann = pow(total, 1.0 / years) - 1.0;
    if (!isfinite(ann)) return 0.0;
    double mdd = fitness_max_drawdown(equity, n);
    if (mdd <= 0.0) return ann > 0.0 ? FITNESS_CALMAR_CAP : 0.0;
    return clamp_calmar(ann / mdd);
}

double fitness_paper_calmar(const double *equity, size_t n, uint32_t trades,
                            double periods_per_year, double calmar_weight) {
    if (!equity || n < 2 || trades == 0) return 0.0;
    double pnl = equity[n - 1] - equity[0];
    double peak = equity[0], dd = 0.0;   /* drawdown in equity units */
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        else if (peak - equity[i] > dd) dd = peak - equity[i];
    }
    double base = fitness_paper(pnl, dd, trades);
    double cal = fitness_calmar(equity, n, periods_per_year);
    return base * (1.0 + calmar_weight * cal);
}
