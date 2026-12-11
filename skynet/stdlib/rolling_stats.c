#include <stddef.h>

typedef struct {
    uint32_t win;
    uint32_t cnt;
    double sum;
    double sq;
} roll_t;

static inline void roll_add(roll_t *r, double v) {
    r->sum += v;
    r->sq += v*v;
    if (r->cnt < r->win) r->cnt++;
    else { /* drop oldest; caller tracks */ }
}

static inline double roll_mean(const roll_t *r) {
    return r->cnt ? r->sum / r->cnt : 0.0;
}

static double win[16];
static size_t head, count;

double skynet_rolling_mean(double x) {
    if (count < 16) count++;
    win[head] = x;
    head = (head + 1) & 15;
    double s = 0;
    for (size_t i = 0; i < count; i++) s += win[i];
    return s / count;
}
