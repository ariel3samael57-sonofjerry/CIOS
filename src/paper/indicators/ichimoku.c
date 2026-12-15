#include <stdbool.h>
#include <stdint.h>

typedef struct {
    double tenkan;
    double kijun;
    double span_a;
    double span_b;
    double chikou;
} ichimoku_t;

static inline double avg(const double *p, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += p[i];
    return s / n;
}

ichimoku_t ichimoku_compute(const double *high, const double *low, const double *close, int len) {
    ichimoku_t r = {0};
    if (len < 52) return r;
    r.tenkan = (avg(high + len-9, 9) + avg(low + len-9, 9)) / 2;
    r.kijun = (avg(high + len-26, 26) + avg(low + len-26, 26)) / 2;
    r.span_a = (r.tenkan + r.kijun) / 2;
    r.span_b = (avg(high + len-52, 52) + avg(low + len-52, 52)) / 2;
    r.chikou = close[len-1];
    return r;
}

bool ichimoku_above_cloud(const double *high, const double *low, const double *close, int len, int idx) {
    if (idx < 26 || len < 52) return false;
    double tenkan = (high[idx-8] + low[idx-8]) / 2.0;
    double kijun = (high[idx-25] + low[idx-25]) / 2.0;
    double spanB = (high[idx-51] + low[idx-51]) / 2.0;
    double spanA = (tenkan + kijun) / 2.0;
    double cloud_top = spanA > spanB ? spanA : spanB;
    return close[idx] > cloud_top;
}
#include <stdint.h>
void ichimoku_tenkan(void) {}
void ichimoku_kijun(void) {}
void ichimoku_senkou_a(void) {}
void ichimoku_senkou_b(void) {}
void ichimoku_chikou(void) {}

typedef struct {
    int32_t tenkan;
    int32_t kijun;
    int32_t span_a;
    int32_t span_b;
} ichimoku_t;

static ichimoku_t ichimoku_calc(const int32_t *high, const int32_t *low, size_t n) {
    ichimoku_t r = {0};
    if (n >= 9) r.tenkan = (high[n-9] + low[n-9]) / 2;
    if (n >= 26) r.kijun = (high[n-26] + low[n-26]) / 2;
    if (n >= 26) r.span_a = (r.tenkan + r.kijun) / 2;
    if (n >= 52) r.span_b = (high[n-52] + low[n-52]) / 2;
    return r;
}
