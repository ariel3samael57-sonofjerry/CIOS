#include <stddef.h>

int max_consecutive_losing_trades(const int *results, size_t n) {
    int max = 0, cur = 0;
    for (size_t i = 0; i < n; i++) {
        cur = results[i] < 0 ? cur + 1 : 0;
        if (cur > max) max = cur;
    }
    return max;
}
