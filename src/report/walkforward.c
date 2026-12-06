#include <stddef.h>

/* walk-forward equity-curve report (paper only) */
int walkforward_equity_report(const char *backtest_path, const char *out_pdf) {
    (void)backtest_path;
    (void)out_pdf;
    /* TODO: load harness curves, emit PDF via cios-model fallback */
    return 0;
}
