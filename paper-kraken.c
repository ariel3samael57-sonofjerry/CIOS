#include "cios.h"

int regime_switch_backtest(const int32_t *prices, int n) {
    if (!prices || n < 2) return 0;
    int switches = 0;
    for (int i = 1; i < n; i++) {
        if ((prices[i] > prices[i-1]) != (prices[i-1] > prices[i-2])) switches++;
    }
    return switches;
}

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
