#include "cios.h"

int walk_forward_stability_test(const history_t *h, size_t n) {
    if (!h || n < 2) return -1;
    int stable = 1;
    for (size_t i = 1; i < n; ++i) {
        if (h[i].score < h[i-1].score * 0.9) {
            stable = 0;
            break;
        }
    }
    return stable;
}
