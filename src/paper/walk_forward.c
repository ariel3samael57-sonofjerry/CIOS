#include "cios.h"

int walk_forward_stability_report(const char *strategy, int folds) {
    if (!strategy || folds < 2) return -1;
    /* paper-only: emit PDF via harness, no keys, no live */
    cios_pdf_emit("walk_forward_stability.pdf", strategy, folds);
    return 0;
}
