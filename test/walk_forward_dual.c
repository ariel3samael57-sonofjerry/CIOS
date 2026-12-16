#include <stdint.h>

int walk_forward_stability_dual(int64_t *equity, size_t n, int tf1, int tf2) {
    if (!equity || n < 4 || tf1 <= 0 || tf2 <= tf1) return -1;
    int64_t prev = equity[0];
    for (size_t i = 1; i < n; i++) {
        if (equity[i] < prev * 95 / 100) return 0;
        prev = equity[i];
    }
    return 1;
}
