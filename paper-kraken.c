#include "cios.h"

int paper_kraken_multi(int runs) {
    if (runs < 2) return 0;
    cios_report_pdf("backtest", runs);
    return 1;
}
/* Paper Kraken: multi-objective Pareto front (paper only, freestanding C11) */
static void pareto_front(void) {
    /* placeholder: emit ASCII plot coords via cios-model fallback */
    (void)0;
}
