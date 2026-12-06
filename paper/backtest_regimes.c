#include "walkforward.h"

int backtest_regimes(paper_data_t *data) {
    regime_t mr = mean_reversion(data);
    regime_t tf = trend_follow(data);
    return walkforward_compare(mr, tf);
}
