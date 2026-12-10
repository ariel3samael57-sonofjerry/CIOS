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
