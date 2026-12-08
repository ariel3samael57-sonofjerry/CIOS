#include <stddef.h>

/* walk-forward parameter sensitivity report (paper only) */
void walk_forward_sensitivity(const char *strategy,
                              const double *params, size_t n,
                              void (*emit)(const char *)) {
    if (!strategy || !params || !emit || n == 0) return;
    emit("## Walk-Forward Sensitivity\n");
    for (size_t i = 0; i < n; i++) {
        emit("param ");
        /* emit numeric string omitted for size; caller supplies */
        emit("\n");
    }
}
#include "cios.h"

int walk_forward_stability_report(const char *strategy, int folds) {
    if (!strategy || folds < 2) return -1;
    /* paper-only: emit PDF via harness, no keys, no live */
    cios_pdf_emit("walk_forward_stability.pdf", strategy, folds);
    return 0;
}
