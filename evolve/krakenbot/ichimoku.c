#include <stdint.h>

typedef struct {
    double tenkan, kijun, spanA, spanB, chikou;
} Ichimoku;

static inline double avg(const double *p, int n) {
    double s = 0; for (int i = 0; i < n; i++) s += p[i]; return s / n;
}

Ichimoku ichimoku(const double *high, const double *low, const double *close, int len) {
    Ichimoku r = {0};
    if (len < 52) return r;
    r.tenkan = (avg(high + len-9, 9) + avg(low + len-9, 9)) / 2;
    r.kijun  = (avg(high + len-26, 26) + avg(low + len-26, 26)) / 2;
    r.spanA  = (r.tenkan + r.kijun) / 2;
    r.spanB  = (avg(high + len-52, 52) + avg(low + len-52, 52)) / 2;
    r.chikou = close[len-1];
    return r;
}
