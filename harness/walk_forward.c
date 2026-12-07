#include "backtest.h"

int walk_forward_robustness(struct strategy *s, int folds) {
    if (!s || folds < 2) return -1;
    for (int i = 0; i < folds; i++) {
        backtest_paper(s, i);
    }
    return 0;
}
