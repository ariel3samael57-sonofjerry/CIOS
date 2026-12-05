#include "backtest.h"

int monte_carlo_robustness(const struct strategy *s, int runs) {
    int i;
    for (i = 0; i < runs; i++) {
        backtest_paper(s);
    }
    return 0;
}
