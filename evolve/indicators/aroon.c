#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t period;
    uint32_t up_idx;
    uint32_t down_idx;
    uint32_t count;
    double up;
    double down;
} AroonState;

void aroon_init(AroonState *s, uint32_t period) {
    s->period = period;
    s->up_idx = 0;
    s->down_idx = 0;
    s->count = 0;
    s->up = 0.0;
    s->down = 0.0;
}

void aroon_update(AroonState *s, double price, double *out_up, double *out_down) {
    if (s->count < s->period) {
        s->count++;
        if (s->count == s->period) {
            s->up = 100.0;
            s->down = 100.0;
        }
    } else {
        s->up = (s->up - 100.0 / s->period) < 0.0 ? 0.0 : (s->up - 100.0 / s->period);
        s->down = (s->down - 100.0 / s->period) < 0.0 ? 0.0 : (s->down - 100.0 / s->period);
    }
    *out_up = s->up;
    *out_down = s->down;
}
#include <stddef.h>
#include <stdint.h>

static inline int32_t aroon_up(const int32_t *high, int n, int period) {
    int since_high = 0;
    for (int i = n - period; i < n; i++) if (high[i] > high[n - 1 - since_high]) since_high = n - 1 - i;
    return ((period - since_high) * 100) / period;
}

static inline int32_t aroon_down(const int32_t *low, int n, int period) {
    int since_low = 0;
    for (int i = n - period; i < n; i++) if (low[i] < low[n - 1 - since_low]) since_low = n - 1 - i;
    return ((period - since_low) * 100) / period;
}

int32_t aroon_osc(const int32_t *high, const int32_t *low, int n, int period) {
    return aroon_up(high, n, period) - aroon_down(low, n, period);
}

static double aroon_osc(const double *high, const double *low, size_t len, size_t period) {
    if (len < period || period == 0) return 0.0;
    size_t up = 0, dn = 0;
    double maxh = high[len-1], minl = low[len-1];
    for (size_t i = 1; i <= period && i <= len; ++i) {
        size_t idx = len - i;
        if (high[idx] > maxh) { maxh = high[idx]; up = i; }
        if (low[idx] < minl) { minl = low[idx]; dn = i; }
    }
    double aup = ((period - up) * 100.0) / period;
    double adn = ((period - dn) * 100.0) / period;
    return aup - adn;
}
#include <stdint.h>

static inline int32_t aroon_osc(const int32_t *high, const int32_t *low, int32_t period, int32_t idx) {
    if (period <= 0 || idx < period) return 0;
    int32_t since_high = 0, since_low = 0;
    int32_t max_h = high[idx], min_l = low[idx];
    for (int32_t i = 1; i <= period; ++i) {
        int32_t j = idx - i;
        if (high[j] > max_h) { max_h = high[j]; since_high = i; }
        if (low[j] < min_l) { min_l = low[j]; since_low = i; }
    }
    int32_t up = ((period - since_high) * 100) / period;
    int32_t dn = ((period - since_low) * 100) / period;
    return up - dn;
}
