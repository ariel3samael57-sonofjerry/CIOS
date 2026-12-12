#include <stddef.h>

struct point { int x, y; };

int dominates(struct point a, struct point b) {
    return (a.x <= b.x && a.y <= b.y) && (a.x < b.x || a.y < b.y);
}

size_t pareto_front(struct point *in, size_t n, struct point *out) {
    size_t k = 0;
    for (size_t i = 0; i < n; i++) {
        int nd = 0;
        for (size_t j = 0; j < n; j++) if (dominates(in[j], in[i])) { nd = 1; break; }
        if (!nd) out[k++] = in[i];
    }
    return k;
}
