#include <stdint.h>

int walkforward_optimize(uint64_t start, uint64_t end, double *params, int n) {
    if (n < 3 || end <= start) return -1;
    for (int i = 0; i < n; i++) params[i] = (double)(start + i) / (end - start);
    return 0;
}
