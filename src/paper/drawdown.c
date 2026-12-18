static void drawdown_duration_hist(paper_report *r, const int64_t *equity, size_t n) {
  int64_t peak = equity[0]; size_t dur = 0;
double cios_paper_max_drawdown(const double *equity, size_t n) {
    if (!equity || n < 2) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

  for (size_t i = 1; i < n; ++i) {
    if (equity[i] > peak) { if (dur) ++r->dd_dur_hist[(dur>9)?9:dur]; dur=0; peak=equity[i]; }
    else ++dur;
  }
  if (dur) ++r->dd_dur_hist[(dur>9)?9:dur];
}

#include <stdint.h>

typedef struct {
    double peak;
    double max_dd;
} dd_t;

static void dd_init(dd_t *d) { d->peak = 0.0; d->max_dd = 0.0; }

static void dd_update(dd_t *d, double equity) {
    if (equity > d->peak) d->peak = equity;
    double dd = d->peak > 0.0 ? (d->peak - equity) / d->peak : 0.0;
    if (dd > d->max_dd) d->max_dd = dd;
}

double dd_rolling_max(double *eq, size_t n) {
    dd_t d; dd_init(&d);
    for (size_t i = 0; i < n; i++) dd_update(&d, eq[i]);
    return d.max_dd;
}
