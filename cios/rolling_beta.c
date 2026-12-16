double cios_rolling_beta(const double *a, const double *m, int len, int win) {
  if (len < win || win < 2) return 0.0;
  double sa = 0, sm = 0, cov = 0, var = 0;
  for (int i = len - win; i < len; i++) { sa += a[i]; sm += m[i]; }
  double ma = sa / win, mm = sm / win;
  for (int i = len - win; i < len; i++) {
    double da = a[i] - ma, dm = m[i] - mm;
    cov += da * dm; var += dm * dm;
  }
  return var > 0 ? cov / var : 0.0;
}
#include <stddef.h>

static double mean(const double *x, size_t n) {
    double s = 0.0; for (size_t i = 0; i < n; i++) s += x[i]; return s / n;
}
static double var(const double *x, size_t n) {
    double m = mean(x, n), s = 0.0;
    for (size_t i = 0; i < n; i++) { double d = x[i] - m; s += d * d; }
    return s / n;
}
static double cov(const double *x, const double *y, size_t n) {
    double mx = mean(x, n), my = mean(y, n), s = 0.0;
    for (size_t i = 0; i < n; i++) s += (x[i] - mx) * (y[i] - my);
    return s / n;
}
double rolling_beta(const double *port, const double *mkt, size_t len, size_t win) {
    if (len < win || win < 2) return 0.0;
    double b = 0.0; size_t cnt = 0;
    for (size_t i = win; i <= len; i++) {
        double v = var(mkt + i - win, win);
        if (v > 0.0) { b += cov(port + i - win, mkt + i - win, win) / v; cnt++; }
    }
    return cnt ? b / cnt : 0.0;
}
#include <stddef.h>

double cios_rolling_beta(const double *port_ret, const double *mkt_ret, size_t n) {
    if (n < 2) return 0.0;
    double sum_p = 0.0, sum_m = 0.0, sum_pm = 0.0, sum_mm = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_p += port_ret[i];
        sum_m += mkt_ret[i];
        sum_pm += port_ret[i] * mkt_ret[i];
        sum_mm += mkt_ret[i] * mkt_ret[i];
    }
    double mean_p = sum_p / n;
    double mean_m = sum_m / n;
    double cov = (sum_pm / n) - (mean_p * mean_m);
    double var_m = (sum_mm / n) - (mean_m * mean_m);
    if (var_m == 0.0) return 0.0;
    return cov / var_m;
}
