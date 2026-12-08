#include <stdint.h>

typedef struct {
    uint32_t window;
    uint32_t count;
    double sum;
    double sumsq;
} roll_stats;

static inline void roll_init(roll_stats *s, uint32_t w) {
    s->window = w; s->count = 0; s->sum = 0.0; s->sumsq = 0.0;
}

static inline void roll_add(roll_stats *s, double v) {
    s->sum += v; s->sumsq += v*v;
    if (s->count < s->window) s->count++;
}

static inline double roll_mean(const roll_stats *s) {
    return s->count ? s->sum / s->count : 0.0;
}
