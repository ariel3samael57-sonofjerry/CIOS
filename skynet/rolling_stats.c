#include <stddef.h>
#include <stdint.h>

typedef struct {
    double *buf;
    size_t cap;
    size_t len;
    size_t head;
    double sum;
} rollwin;

static void rollwin_init(rollwin *w, double *buf, size_t cap) {
    w->buf = buf; w->cap = cap; w->len = 0; w->head = 0; w->sum = 0.0;
}

static void rollwin_add(rollwin *w, double v) {
    if (w->len < w->cap) {
        w->buf[w->len++] = v; w->sum += v;
    } else {
        w->sum -= w->buf[w->head]; w->buf[w->head] = v; w->sum += v;
        w->head = (w->head + 1) % w->cap;
    }
}

static double rollwin_mean(const rollwin *w) {
    return w->len ? w->sum / w->len : 0.0;
}

int main(void) {
    double b[4]; rollwin w; rollwin_init(&w, b, 4);
    rollwin_add(&w, 1.0); rollwin_add(&w, 3.0);
    if ((int)(rollwin_mean(&w) * 100) != 200) return 1;
    rollwin_add(&w, 5.0); rollwin_add(&w, 7.0);
    if ((int)(rollwin_mean(&w) * 100) != 400) return 1;
    return 0;
}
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
