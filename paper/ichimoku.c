#include <stdint.h>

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
