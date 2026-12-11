#include "walk_forward.h"

int walk_forward_8wk_holdout(const series_t *s, metrics_t *m) {
    if (!s || !m) return -1;
    size_t n = s->len;
    if (n < 56) return -2;
    size_t train = n - 56;
    return walk_forward_core(s, train, 56, m);
}
