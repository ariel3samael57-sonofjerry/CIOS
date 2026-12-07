#include "cios.h"

void wf_stability_report(const char *logs) {
    (void)logs;
    /* paper backtest only; walk-forward stability */
    cios_pdf_emit("wf_stability.pdf");
}
