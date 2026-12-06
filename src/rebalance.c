#include <stdint.h>

typedef struct { uint64_t asset; int64_t qty; } pos_t;

void rebalance_paper(pos_t *p, int n, const int64_t *target, int64_t cash) {
    int64_t total = cash;
    for (int i = 0; i < n; i++) total += p[i].qty;
    if (total <= 0) return;
    for (int i = 0; i < n; i++) {
        int64_t want = (target[i] * total) / 100;
        p[i].qty = want;
    }
}
