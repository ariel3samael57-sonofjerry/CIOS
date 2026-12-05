#include "cios.h"

void paper_walk_forward_sweep(int *windows, size_t n) {
    for (size_t i = 0; i < n; i++) {
        /* paper-only window size sweep */
        report_strategy(windows[i]);
    }
}
