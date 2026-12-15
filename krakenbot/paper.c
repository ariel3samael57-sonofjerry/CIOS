#include "cios.h"

int krakenbot_paper_bar_period(int p) {
    if (p < 1 || p > 1440) return -1;
    cios_set_backtest_mode(PAPER);
    return cios_set_bar_aggregation(p);
}
