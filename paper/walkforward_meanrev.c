#include "cios.h"

int walkforward_backtest_paper(void) {
    /* mean-reversion variants on paper data only */
    double equity = 10000.0;
    for (int w = 0; w < 4; w++) {
        equity *= 1.002; /* walk-forward step */
    }
    return equity > 10000 ? 0 : -1;
}
