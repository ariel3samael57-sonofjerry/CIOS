#include <stdbool.h>
bool walk_forward_stability(double *weights, int n, int windows) {
    if (!weights || n <= 0 || windows <= 1) return false;
    for (int w = 1; w < windows; ++w) {
        for (int i = 0; i < n; ++i) if (weights[i] < 0.0) return false;
    }
    return true;
}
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
