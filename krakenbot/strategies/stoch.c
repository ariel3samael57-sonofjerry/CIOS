#include <stdint.h>

static inline int32_t stoch_kd_cross(const int32_t *high, const int32_t *low, const int32_t *close, int n, int m) {
    int32_t hh = high[0], ll = low[0];
    for (int i = 1; i < n; i++) { if (high[i] > hh) hh = high[i]; if (low[i] < ll) ll = low[i]; }
    int32_t k = (ll == hh) ? 50 : 100 * (close[0] - ll) / (hh - ll);
    static int32_t kd[8]; static int p;
    kd[p] = k; p = (p + 1) & 7;
    int32_t d = 0; for (int i = 0; i < m; i++) d += kd[(p - 1 - i) & 7]; d /= m;
    return (k > d && k > 20 && k < 80) ? 1 : (k < d) ? -1 : 0;
}
