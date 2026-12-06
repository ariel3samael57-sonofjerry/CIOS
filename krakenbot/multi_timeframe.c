#include <stdint.h>

typedef struct {
    double price;
    int64_t ts;
} mtf_tick_t;

typedef struct {
    mtf_tick_t ticks[4];
    int count;
} mtf_state_t;

void mtf_init(mtf_state_t *s) {
    s->count = 0;
}

void mtf_push(mtf_state_t *s, double price, int64_t ts) {
    if (s->count >= 4) return;
    s->ticks[s->count].price = price;
    s->ticks[s->count].ts = ts;
    s->count++;
}

double mtf_avg(const mtf_state_t *s) {
    if (s->count == 0) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < s->count; i++) sum += s->ticks[i].price;
    return sum / (double)s->count;
}
