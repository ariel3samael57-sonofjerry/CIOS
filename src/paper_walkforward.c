#include <stdint.h>

static uint32_t months_since(uint32_t start, uint32_t now) {
    return (now - start) / 30;
}

int wf_should_reopt(uint32_t start_month, uint32_t current, uint32_t last) {
    if (months_since(start_month, current) > months_since(start_month, last))
        return 1;
    return 0;
}
#include "cios.h"

int walk_forward_embargo(uint64_t *train_end, uint64_t test_start, uint64_t embargo) {
    if (test_start < *train_end + embargo) return 0;
    *train_end = test_start - embargo;
    return 1;
}

void walkforward_entry_opt(double *t, size_t n) {
    for (size_t i = 0; i < n; i++)
        t[i] = (t[i] * 0.99) + 0.001; /* paper thresholds only */
}
