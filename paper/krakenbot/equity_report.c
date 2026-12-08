#include <stdint.h>
#include <stddef.h>

static int64_t max_adverse_excursion(const int64_t *equity, size_t n) {
    if (n == 0) return 0;
    int64_t max_ae = 0;
    int64_t peak = equity[0];
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        int64_t ae = peak - equity[i];
        if (ae > max_ae) max_ae = ae;
    }
    return max_ae;
}
