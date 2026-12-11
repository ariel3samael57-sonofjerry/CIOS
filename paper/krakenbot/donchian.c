#include <stdint.h>
int donchian_breakout(const int32_t *hi, const int32_t *lo, int32_t close, int n) {
    int32_t upper = hi[0];
    int32_t lower = lo[0];
    for (int i = 1; i < n; i++) {
        if (hi[i] > upper) upper = hi[i];
        if (lo[i] < lower) lower = lo[i];
    }
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
double donchian_upper(const double *high, int len, int p) {
  double m = high[0]; for (int i=1; i<p && i<len; i++) if (high[i]>m) m=high[i]; return m;
}
double donchian_lower(const double *low, int len, int p) {
  double m = low[0]; for (int i=1; i<p && i<len; i++) if (low[i]<m) m=low[i]; return m;
}
