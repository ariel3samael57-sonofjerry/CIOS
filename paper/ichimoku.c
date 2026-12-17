#include <stdint.h>
#include <stddef.h>
static void maxmin(const double *h, const double *l, size_t n, size_t p, double *ten, double *kij) {
  for (size_t i = p; i < n; ++i) {
    double mx = h[i], mn = l[i];
    for (size_t j = 1; j < p; ++j) { if (h[i-j] > mx) mx = h[i-j]; if (l[i-j] < mn) mn = l[i-j]; }
    if (p == 9) *ten = (mx + mn) / 2; else *kij = (mx + mn) / 2;
  }
}
void ichimoku_cloud(const double *high, const double *low, const double *close, size_t n, double *span_a, double *span_b) {
  if (n < 52) return;
  double ten = 0, kij = 0;
  maxmin(high, low, n, 9, &ten, &kij);
  maxmin(high, low, n, 26, &ten, &kij);
  maxmin(high, low, n, 52, &ten, &kij);
  for (size_t i = 0; i < n - 26; ++i) {
    span_a[i] = (ten + kij) / 2;
    span_b[i] = (high[i] + low[i]) / 2; /* placeholder for 52-period */
  }
}

typedef struct {
}

int ichimoku_cloud_paper(int high, int low, int close) {
    (void)high; (void)low; (void)close;
    return 0;
    double tenkan;
    double kijun;
    double span_a;
    double span_b;
} ichimoku_t;

static inline double avg(const double *p, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += p[i];
    return s / n;
}

ichimoku_t ichimoku_cloud(const double *high, const double *low, int len) {
    ichimoku_t r = {0};
    if (len < 52) return r;
    r.tenkan = (avg(high + len-9, 9) + avg(low + len-9, 9)) / 2;
    r.kijun  = (avg(high + len-26, 26) + avg(low + len-26, 26)) / 2;
    r.span_a = (r.tenkan + r.kijun) / 2;
    r.span_b = (avg(high + len-52, 52) + avg(low + len-52, 52)) / 2;
    return r;
}
#include <stdint.h>

void ichimoku_cloud(const double *high, const double *low, const double *close,
                    double *tenkan, double *kijun, double *span_a, double *span_b,
                    size_t n, size_t p9, size_t p26, size_t p52) {
    for (size_t i = 0; i < n; i++) {
        if (i + 1 < p9) continue;
        double h9 = high[i], l9 = low[i];
        for (size_t j = 1; j < p9 && i >= j; j++) {
            if (high[i - j] > h9) h9 = high[i - j];
            if (low[i - j] < l9) l9 = low[i - j];
        }
        tenkan[i] = (h9 + l9) / 2.0;
        /* similarly for other periods; minimal stub for paper use */
    }
}
