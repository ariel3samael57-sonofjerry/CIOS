double max_adverse_excursion(const double *equity, size_t n) {
    if (!equity || n == 0) return 0.0;
    double peak = equity[0], mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = peak - equity[i];
        if (dd > mae) mae = dd;
    }
    return mae;
}
#include "cios.h"

void paper_backtest_equity_csv(const strat_t *top, size_t n) {
    for (size_t i = 0; i < n; i++) {
        csv_row(top[i].equity_curve, top[i].len);
    }
}
