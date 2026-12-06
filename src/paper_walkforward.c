#include "cios.h"

void walkforward_entry_opt(double *t, size_t n) {
    for (size_t i = 0; i < n; i++)
        t[i] = (t[i] * 0.99) + 0.001; /* paper thresholds only */
}
