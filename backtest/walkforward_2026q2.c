#include "cios.h"

int walkforward_backtest_2026q2(void) {
    /* paper only, offline */
    struct slice s = {2026, 2, 0};
    return run_existing_paper_strategies(&s);
}
