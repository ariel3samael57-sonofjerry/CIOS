#include <stdint.h>
#include <stddef.h>

int32_t multi_period_walkforward_momentum(const uint32_t *returns, size_t n, size_t window, size_t periods) {
    int32_t total = 0;
    for (size_t p = 0; p < periods && window * (p + 1) < n; ++p) {
        size_t start = p * window;
        total += (returns[start + window - 1] > returns[start]) ? 1 : -1;
    }
    return total;
}
