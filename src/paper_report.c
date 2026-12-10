#include "cios.h"

void paper_backtest_equity_csv(const strat_t *top, size_t n) {
    for (size_t i = 0; i < n; i++) {
        csv_row(top[i].equity_curve, top[i].len);
    }
}
